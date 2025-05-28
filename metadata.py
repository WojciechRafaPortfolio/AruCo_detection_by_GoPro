import telemetry_parser
from typing import Dict, List, Tuple
from camera_transformation import quaternion_to_euler

class InterpolatedData:
    def __init__(self, name: str, input_data: Dict[int, List], dividers: Dict[int, List], data_iter_in_set: int, df):
        self.first_ok_data_it: int = -1
        self.last_ok_data_it: int = -1
        self.first_ok_data_time: float = -1   # s
        self.last_ok_data_time: float = -1    # s

        self.range_min = df.loc[name, "min"]
        self.range_max = df.loc[name, "max"]

        self.time_interval: int = 1

        self.output_data_dict: Dict[float, Tuple[bool, float]] = {}
        self.output_key_list: List[float] = []
        self.output_data_list: List[Tuple[bool, float]] = []

        keys = list(input_data.keys())
        items = list(input_data.values())

        for index, key in enumerate(keys):
            if len(input_data) - 1 != index:
                number_of_element_in_time_interval = len(items[index])
                self.time_interval = (keys[index + 1] - key) // number_of_element_in_time_interval

            for local_index, data_set in enumerate(items[index]):
                value_scaled = float(data_set[data_iter_in_set]) / dividers[key][data_iter_in_set]
                is_in_range = (value_scaled >= self.range_min) and (value_scaled <= self.range_max)

                interpolated_time: float = (key + self.time_interval * local_index) / 1000000

                if is_in_range:
                    if self.first_ok_data_it == -1:
                        self.first_ok_data_it = len(self.output_data_dict) + 1
                        self.first_ok_data_time = interpolated_time

                    self.last_ok_data_it = len(self.output_data_dict) + 1
                    self.last_ok_data_time = interpolated_time

                self.output_data_dict[interpolated_time] = (is_in_range, value_scaled)

        self.output_key_list = list(self.output_data_dict.keys())
        self.output_data_list = list(self.output_data_dict.values())

        if self.first_ok_data_it == -1:
            raise Exception('none of data of {} in range, range - min: {}, max {}'.format(name, self.range_min, self.range_max))

    def get_interpolation_to_time(self, verified_time: float) -> Tuple[bool, float]:
        if verified_time < self.first_ok_data_time or verified_time > self.last_ok_data_time:
            return False, -1.0

        time_diff = -1  # -1 mean first cycle
        for idx, tested_time in enumerate(self.output_key_list):
            new_time_diff = abs(tested_time - verified_time)

            if new_time_diff < time_diff or time_diff == -1:
                time_diff = new_time_diff
            else:   # that situation mean that we pass the nearest time
                time_before = self.output_key_list[idx - 1]

                interpolation_ratio = verified_time - time_before / tested_time - time_before

                data_diff = self.output_data_list[idx][1] - self.output_data_list[idx - 1][1]
                interpolated_data = self.output_data_list[idx - 1][1] + data_diff * interpolation_ratio

                return True, interpolated_data
        max_end_time = 1.0 # if diff on the end of movie be less than that, it will not be acknowledge as error
        if time_diff < max_end_time:
            return True, self.output_data_list[-1][1]

        raise Exception("function get_interpolation_to_time didn't found the closest time")

def get_closed_rotation(verified_time: float, rotation: Dict[float, List[float]]) -> Tuple[bool, float]:
    time_diff = -1  # -1 mean first cycle
    for time, rotation in rotation.items():
        new_time_diff = abs(time - verified_time)
        if new_time_diff < time_diff or time_diff == -1:
            time_diff = new_time_diff
        else:   # that situation mean that we pass the nearest time
            return rotation
    raise Exception("function get_interpolation_to_time didn't found the closest time")


def read_telemetry(path_to_file: str, data_limit_df) ->Tuple[Dict, InterpolatedData, InterpolatedData, InterpolatedData]:
    rotation_org = {}
    gps_org: Dict[int, List[List[int]]] = {}
    gps_dividers: Dict[int, List] = {}

    tp = telemetry_parser.Parser(path_to_file)
    telementry = tp.telemetry()

    print('Camera: ', tp.camera)
    print('Model: ', tp.model)

    is_first = True
    for element in telementry:
        if is_first:    # first element have wrong data
            is_first = False
            continue

        # rotation
        for time_rotation_dict in element['Quaternion']["Data"]:
            rotation_org[time_rotation_dict['t']] = [time_rotation_dict['v']['w'],
                                                 time_rotation_dict['v']['x'],
                                                 time_rotation_dict['v']['y'],
                                                 time_rotation_dict['v']['z']]

        # gps pos
        gps_org[element['GPS']["TimestampUs"]] = []
        gps_dividers[element['GPS']["TimestampUs"]] = element['GPS']["Scale"]
        for gps_data in element['GPS']["Data"]:
            gps_org[element['GPS']["TimestampUs"]].append(gps_data)

    # df = pd.read_csv("Data_limits.csv", index_col=0)  # to remove
    rotation_euler = {}
    for time, rotations_quaterion in rotation_org.items():
        rotation_euler[time] = quaternion_to_euler(rotations_quaterion)


    GPS_latitude = InterpolatedData("GPS_latitude", gps_org, gps_dividers, 0,  data_limit_df)
    GPS_longitude = InterpolatedData("GPS_longitude", gps_org, gps_dividers, 1,  data_limit_df)
    GPS_height = InterpolatedData("GPS_height", gps_org, gps_dividers, 2, data_limit_df)

    return rotation_euler, GPS_latitude, GPS_longitude, GPS_height
