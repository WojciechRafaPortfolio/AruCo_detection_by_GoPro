import telemetry_parser
# import gopro_overlay
import gpmf
import ffmpeg
from typing import Dict

def read_telemetry(path_to_file: str):

    # rotation: Dict = {}
    # tp = telemetry_parser.Parser(path_to_file)
    # telementry = tp.telemetry()
    # # data = tp.parse()
    #
    # print('Camera: ', tp.camera)
    # print('Model: ', tp.model)
    #
    # # return all telemetry as an array of dicts
    # # print('Telemetry', tp.telemetry())
    #
    # # format the values with units etc
    # # print('Telemetry formatted', tp.telemetry(human_readable=True))
    #
    # # return only gyro and accel with timestamps, normalized to a single orientation and scaled to deg/s and m/s2
    # # print('Normalized IMU', tp.normalized_imu())
    #
    # # if 'GPS5' in data.paths:
    # #     gps_data = data.get('GPS5')
    #
    # is_first = True
    # for element in telementry:
    #     if is_first:    # first element have wrong data
    #         is_first = False
    #         continue
    #
    #     for time_rotation_dict in element['Quaternion']["Data"]:
    #         rotation[time_rotation_dict['t']] = [time_rotation_dict['v']['w'],
    #                                              time_rotation_dict['v']['x'],
    #                                              time_rotation_dict['v']['y'],
    #                                              time_rotation_dict['v']['z']]
    #
    # print("")

    # Read the binary stream from the file
    stream = gpmf.io.extract_gpmf_stream(path_to_file)

    # Extract GPS low level data from the stream
    gps_blocks = gpmf.gps.extract_gps_blocks(stream)

    # Parse low level data into more usable format
    gps_data = list(map(gpmf.gps.parse_gps_block, gps_blocks))

    print("")