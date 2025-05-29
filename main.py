from typing import Dict, Tuple, List

import cv2
import cv2.aruco as aruco

import numpy as np

import camera_transformation
import metadata
import write_to_csv
import os

import warnings
import pandas as pd

from camera_transformation import CameraInternalParameters

import time

from parallel_aruco import run_parallel_aruco_detection
from progress_bar import ProgressBar

# video_path = 'big_files/100GOPRO/GX010018.MP4'
# video_path = 'big_files/100GOPRO/GX010010.MP4'
# video_path = 'big_files/100GOPRO/GX010030.MP4'
video_path = 'big_files/100GOPRO/GX010031.MP4'
camera_name = "GoPro_11Black"

marker_length = 100  # 100 mm, aruco size

window_name = "Detekcja_kodow_ArUco"
is_window_shown = False
window_size = (900, 500)

is_progress_bar_shown = True

is_drone_position_log = True
drone_position_log_frequency_s = 0.5

parallel_aruco_frames_batch = 120

# ArUco dictionary type
aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_4X4_50)

# detecion parameters
parameters = aruco.DetectorParameters()

detector = aruco.ArucoDetector(aruco_dict, parameters)

# required by
marker_half = marker_length / 2
aruco_object_points = np.array([
    [-marker_half,  marker_half, 0],
    [ marker_half,  marker_half, 0],
    [ marker_half, -marker_half, 0],
    [-marker_half, -marker_half, 0]
], dtype=np.float32)


def main() -> int:
    main_loop_start_time = time.perf_counter()
    detect_markers_time = 0
    solve_pnp_time = 0
    window_display_time = 0
    progress_bar_time = 0

    is_video_file_exist = os.path.exists(video_path)
    if not is_video_file_exist:
        raise FileNotFoundError(f"Plik {video_path} nie istnieje. Sprawdź ścieżkę.")

    data_file_df = pd.read_csv("config.csv", index_col=0)
    data_limit_df = pd.read_csv("Data_limits.csv", index_col=0)
    cam_inter_param = CameraInternalParameters(camera_name)

    rotation, GPS_latitude, GPS_longitude, GPS_height = metadata.read_telemetry(video_path, data_limit_df)

    detection_position: Dict[int, List[Tuple[float, float, float], float, float]] = {}

    last_pos_log_time = 0
    camera_pos_log_dict: Dict[float, Tuple[float, float]] = dict()

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        raise Exception('Cannot open video file')

    fps = cap.get(cv2.CAP_PROP_FPS)
    all_frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    all_frames = []
    frame_indices = []
    cap = cv2.VideoCapture(video_path)
    frame_idx = 0

    # pb_read_file = ProgressBar(bg_color=(250, 0, 0))
    # while True:
    #     ret, frame = cap.read()
    #     if not ret:
    #         break
    #     all_frames.append(frame)
    #     frame_indices.append(frame_idx)
    #     frame_idx += 1
    #
    #     pb_read_file.update(frame_idx / all_frame_count)
    #     pb_read_file.show('Process 1 - read file')
    #
    # cap.release()

    pb_read_file = ProgressBar(bg_color=(250, 0, 0))

    detection_results_all = {}

    loop_itr = 0
    while True:
        is_last = False
        frames_batch = []
        for i in range(parallel_aruco_frames_batch):
            ret, frame = cap.read()
            if not ret:
                is_last = True
                break
            frames_batch.append(frame)

        # Arucu detecion
        detection_results_all.update(run_parallel_aruco_detection(frames_batch, detector))

        pb_read_file.update(loop_itr * parallel_aruco_frames_batch / all_frame_count)
        pb_read_file.show('Process 1 - parallel aruco')

        if is_last:
            break

    cap.release()

    coordinates_gps_manager =  camera_transformation.CoordinatesGPS(data_file_df, data_limit_df)

    progress_bar = ProgressBar()

    for frame_counter in range(len(all_frames)):
        frame = all_frames[frame_counter]

        frame_counter += 1
        actual_time = frame_counter / fps

        if is_progress_bar_shown:
            progress_bar_begin = time.perf_counter()
            progress_bar.update(frame_counter/ all_frame_count)
            progress_bar.show('Main loop')
            progress_bar_end = time.perf_counter()
            progress_bar_time += progress_bar_end - progress_bar_begin

        camera_coordinats = (GPS_longitude.get_interpolation_to_time(actual_time)[1],
                             GPS_latitude.get_interpolation_to_time(actual_time)[1])

        if is_drone_position_log and (actual_time - last_pos_log_time) > drone_position_log_frequency_s:
            last_pos_log_time = actual_time
            camera_pos_log_dict[actual_time] = camera_coordinats

        # Arucu detecion read
        corners, ids = detection_results_all.get(frame_counter, (None, None))

        if ids is not None:
            # Draw detected
            aruco.drawDetectedMarkers(frame, corners, ids)

            # to_remove_latitude = GPS_latitude.get_interpolation_to_time(actual_time)[1]
            # to_remove_longtitude = GPS_longitude.get_interpolation_to_time(actual_time)[1]
            camera_pos_x_y = coordinates_gps_manager.coordinates_to_cartesian_mm(
                camera_coordinats[0], camera_coordinats[1]
            )

            # lenght in mm
            camera_pos = (camera_pos_x_y[0], camera_pos_x_y[1], GPS_height.get_interpolation_to_time(actual_time)[1] * 1000)
            camera_rot = metadata.get_closed_rotation(actual_time, rotation)

            for i in range(len(ids)):
                img_points = corners[i][0].astype(np.float32)
                solve_pnp_begin = time.perf_counter()
                success_solve_PNP, rvec, tvec = cv2.solvePnP(aruco_object_points,
                                                             img_points,
                                                             cam_inter_param.camera_matrix,
                                                             cam_inter_param.dist_coeffs)
                solve_pnp_end = time.perf_counter()
                solve_pnp_time += solve_pnp_end - solve_pnp_begin

                if not success_solve_PNP:
                    warnings.warn("solvePnP failed in frame {}, {} s".format(frame_counter, actual_time))
                    continue

                # Transformation to world parameter
                marker_world = camera_transformation.transform_to_world(camera_pos, camera_rot, rvec, tvec)
                aruco_coordinates = coordinates_gps_manager.cartesian_mm_to_coordinates(
                    marker_world[0], marker_world[1])

                print("Różnica w pozycji: ", marker_world[0] - camera_pos[0], marker_world[1] - camera_pos[1], marker_world[2] - camera_pos[2], " mm")

                print(f"Znacznik {ids[i][0]} -> Pozycja w świecie : {marker_world[0] / 1000} m {marker_world[1] / 1000} m {marker_world[2]/1000} m, koordynaty : {aruco_coordinates[0]}° {aruco_coordinates[1]}°")

                if int(ids[i][0]) not in detection_position:
                    detection_position[int(ids[i][0])] = []

                detection_position[int(ids[i][0])].append((marker_world[0],
                                                           marker_world[1],
                                                           marker_world[2],
                                                           aruco_coordinates[0],
                                                           aruco_coordinates[1]))
        window_display_begin = time.perf_counter()
        if is_window_shown:
            # Draw detected
            aruco.drawDetectedMarkers(frame, corners, ids)

            resized_frame = cv2.resize(frame, window_size, interpolation=cv2.INTER_AREA)
            cv2.imshow(window_name, resized_frame)

            if (cv2.waitKey(1) & 0xFF == ord('q') or
                    cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1):
                break

        window_display_end = time.perf_counter()
        window_display_time += window_display_end - window_display_begin

    main_loop_stop_time = time.perf_counter()
    main_loop_time = main_loop_stop_time - main_loop_start_time

    print("cała pętla - {}, detect_markers {}, solvePNP {}, window {}, progress_bar {}".format(main_loop_time,
                                                                                              detect_markers_time,
                                                                                              solve_pnp_time,
                                                                                              window_display_time,
                                                                                              progress_bar))
    print("detect_markers {} %, solvePNP {} %, window {} %, progress_bar {} %".format(100 * detect_markers_time / main_loop_time,
                                                      100 * solve_pnp_time / main_loop_time,
                                                      100 * window_display_time / main_loop_time,
                                                      100 * progress_bar_time / main_loop_stop_time))

    cap.release()
    cv2.destroyAllWindows()

    detection_position_array: Dict[int, np.array] = {}

    for key, value in detection_position.items():
        detection_position_array[key] = np.array(value)

    for key, value in detection_position_array.items():
        print("Element ", key)
        print("Średnia ", np.mean(value, axis=0))
        print("Mediana ", np.median(value, axis=0), "\n\n")

    write_to_csv.create_csv_of_aruco_pos(detection_position_array, video_path)
    write_to_csv.create_csv_of_camera_pos(camera_pos_log_dict, video_path)

    return 0

if __name__ == '__main__':
    main()
