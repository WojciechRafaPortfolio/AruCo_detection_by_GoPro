import telemetry_parser
# import gopro_overlay
# import gpmf
# import gpxpy
# import ffmpeg
from typing import Dict, List, Tuple
import pandas as pd

class InterpolatedData:
    def __init__(self, name: str, input_data: Dict[int, List], dividers: Dict[int, List], data_iter_in_set: int, df):
        self.first_ok_data_it: int = -1
        self.last_ok_data_it: int = -1
        self.first_ok_data_time: int = -1
        self.last_ok_data_time: int = -1

        self.range_min = df.loc[name, "min"]
        self.range_max = df.loc[name, "max"]

        self.time_interval: int = 1

        self.output_data: Dict[int, Tuple[bool, float]] = {}

        keys = list(input_data.keys())
        items = list(input_data.values())

        for index, key in enumerate(keys):
            if len(input_data) - 1 != index:
                number_of_element_in_time_interval = len(items[index])
                self.time_interval = (keys[index + 1] - key) // number_of_element_in_time_interval

            for local_index, data_set in enumerate(items[index]):
                value_scaled = float(data_set[data_iter_in_set]) / dividers[key][data_iter_in_set]
                is_in_range = (value_scaled >= self.range_min) and (value_scaled <= self.range_max)

                interpolated_time: int = key + self.time_interval * local_index

                if is_in_range:
                    if self.first_ok_data_it == -1:
                        self.first_ok_data_it = len(self.output_data) + 1
                        self.first_ok_data_time = interpolated_time

                    self.last_ok_data_it = len(self.output_data) + 1
                    self.last_ok_data_time = interpolated_time

                self.output_data[interpolated_time] = (is_in_range, value_scaled)




def read_telemetry(path_to_file: str) ->Tuple[Dict, InterpolatedData, InterpolatedData, InterpolatedData]:
    # version 1

    rotation: Dict = {}
    gps_org: Dict[int, List[List[int]]] = {}
    gps_dividers: Dict[int, List] = {}

    tp = telemetry_parser.Parser(path_to_file)
    telementry = tp.telemetry()
    # data = tp.parse()

    print('Camera: ', tp.camera)
    print('Model: ', tp.model)

    # return all telemetry as an array of dicts
    # print('Telemetry', tp.telemetry())

    # # format the values with units etc
    # # print('Telemetry formatted', tp.telemetry(human_readable=True))
    #
    # # return only gyro and accel with timestamps, normalized to a single orientation and scaled to deg/s and m/s2
    # # print('Normalized IMU', tp.normalized_imu())
    #
    # # if 'GPS5' in data.paths:
    # #     gps_data = data.get('GPS5')
    #
    is_first = True
    for element in telementry:
        if is_first:    # first element have wrong data
            is_first = False
            continue

        # rotation
        for time_rotation_dict in element['Quaternion']["Data"]:
            rotation[time_rotation_dict['t']] = [time_rotation_dict['v']['w'],
                                                 time_rotation_dict['v']['x'],
                                                 time_rotation_dict['v']['y'],
                                                 time_rotation_dict['v']['z']]

        # gps pos
        gps_org[element['GPS']["TimestampUs"]] = []
        gps_dividers[element['GPS']["TimestampUs"]] = element['GPS']["Scale"]
        for gps_data in element['GPS']["Data"]:
            gps_org[element['GPS']["TimestampUs"]].append(gps_data)

    df = pd.read_csv("Data_limits.csv", index_col=0)

    # name: str, input_data: Dict[int, List], data_iter_in_set: int, divider: int, df

    GPS_latitude = InterpolatedData("GPS_latitude", gps_org, gps_dividers, 0,  df)
    GPS_longitude = InterpolatedData("GPS_longitude", gps_org, gps_dividers, 1,  df)
    GPS_height = InterpolatedData("GPS_height", gps_org, gps_dividers, 2, df)

    print("")

    return rotation, GPS_latitude, GPS_longitude, GPS_height

# version 2


    # # Read the binary stream from the file
    # stream = gpmf.io.extract_gpmf_stream(path_to_file)
    #
    # # Extract GPS low level data from the stream
    # gps_blocks = gpmf.gps.extract_gps_blocks(stream)
    #
    # # Parse low level data into more usable format
    # gps_data = list(map(gpmf.gps.parse_gps_block, gps_blocks))
    #
    # gpx = gpxpy.gpx.GPX()
    # gpx_track = gpxpy.gpx.GPXTrack()
    # gpx.tracks.append(gpx_track)
    # gpx_track.segments.append(gpmf.gps.make_pgx_segment(gps_data))
    #
    # print(gpx.to_xml())

    print("")