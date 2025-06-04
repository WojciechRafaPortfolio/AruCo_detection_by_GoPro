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
import time
from tkinter import filedialog

from camera_transformation import CameraInternalParameters
from parallel_aruco import detect_markers_batch
from progress_bar import ProgressBar

# video_path = 'big_files/100GOPRO/GX010051.MP4'

video_path = filedialog.askopenfilename(
    title="Wybierz analizowane video",
    filetypes=[("Film MP4 z GoPro", "*.MP4")]
)

camera_name = "GoPro_11Black"

marker_length = 100  # 100 mm, aruco size



# aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_4X4_50)
# parameters = aruco.DetectorParameters()
# detector = aruco.ArucoDetector(aruco_dict, parameters)

marker_half = marker_length / 2
aruco_object_points = np.array([
    [-marker_half,  marker_half, 0],
    [ marker_half,  marker_half, 0],
    [ marker_half, -marker_half, 0],
    [-marker_half, -marker_half, 0]
], dtype=np.float32)

def main() -> int:
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Plik {video_path} nie istnieje. Sprawdź ścieżkę.")

    data_file_df = pd.read_csv("config.csv", index_col=0)
    data_limit_df = pd.read_csv("Data_limits.csv", index_col=0)
    cam_inter_param = CameraInternalParameters(camera_name)

    window_name = "Detekcja_kodow_ArUco"

    if int(data_file_df.loc[data_file_df["name"] == "is_window_shown", "value"].values[0]) == 1:
        is_window_shown = True
    else:
        is_window_shown = False

    window_size = (900, 500)

    if int(data_file_df.loc[data_file_df["name"] == "is_drone_position_log", "value"].values[0]) == 1:
        is_drone_position_log = True
    else:
        is_drone_position_log = False
    drone_position_log_frequency_s = float(data_file_df.loc[data_file_df["name"] == "drone_position_log_frequency_s", "value"].values[0])

    frame_batch_size = int(data_file_df.loc[data_file_df["name"] == "frame_batch_size", "value"].values[0])

    # Video processing configuration
    frame_step = frame_batch_size = int(data_file_df.loc[data_file_df["name"] == "frame_step", "value"].values[0])            # Process every n-th frame (e.g., every 5th frame)
    start_limit_s = float(data_file_df.loc[data_file_df["name"] == "start_limit_s", "value"].values[0])      # Skip frames before 10 seconds
    stop_limit_s = float(data_file_df.loc[data_file_df["name"] == "stop_limit_s", "value"].values[0])          # -1 means no upper time limit


    rotation, GPS_latitude, GPS_longitude, GPS_height = metadata.read_telemetry(video_path, data_limit_df)

    detection_position: Dict[int, List[Tuple[float, float, float, float, float]]] = {}
    last_pos_log_time = 0
    camera_pos_log_dict: Dict[float, Tuple[float, float]] = dict()

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise Exception('Cannot open video file')

    fps = cap.get(cv2.CAP_PROP_FPS)
    all_frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    coordinates_gps_manager = camera_transformation.CoordinatesGPS(data_file_df, data_limit_df)

    main_loop_start_time = time.perf_counter()
    detect_markers_time = 0
    read_frame_time = 0
    show_window_time = 0

    already_detected = set()

    frame_counter = 0
    pending_frames = []
    pending_times = []

    is_init_camera_height_valid, init_height = GPS_height.get_interpolation_to_time(0.5)
    if not is_init_camera_height_valid:
        raise Exception("init camera height isn't correct")

    main_pb = ProgressBar()
    while True:
        frame_counter += 1

        read_frame_begin = time.perf_counter()

        actual_time = frame_counter / fps
        # Skip frames according to frame_step and first and last frames miss
        is_frame_miss = (start_limit_s != -1 and actual_time < start_limit_s) or (stop_limit_s != -1 and actual_time > stop_limit_s)
        if frame_counter % frame_step == 0 and not is_frame_miss:
            ret, frame = cap.read()
            if not ret:
                break
        else:
            cap.grab()
            continue

        read_frame_end = time.perf_counter()
        read_frame_time += (read_frame_end - read_frame_begin)

        main_pb.update(frame_counter / all_frame_count)
        main_pb.show('Main loop')

        pending_frames.append(frame)
        pending_times.append(actual_time)

        if len(pending_frames) >= frame_batch_size:
            detect_markers_begin = time.perf_counter()
            batch_results = detect_markers_batch(pending_frames)
            detect_markers_end = time.perf_counter()
            detect_markers_time += (detect_markers_end - detect_markers_begin)

            for idx, (corners, ids, rejected) in enumerate(batch_results):
                frame = pending_frames[idx]
                actual_time = pending_times[idx]

                (is_longitude_correct, interpolated_longitude) =  GPS_longitude.get_interpolation_to_time(actual_time)
                (is_latitude_correct, interpolated_latitude) =  GPS_latitude.get_interpolation_to_time(actual_time)

                if not is_longitude_correct or not is_latitude_correct:
                    continue

                camera_coordinats = (
                    interpolated_longitude,
                    interpolated_latitude
                )

                if is_drone_position_log and (actual_time - last_pos_log_time) > drone_position_log_frequency_s:
                    last_pos_log_time = actual_time
                    camera_pos_log_dict[actual_time] = camera_coordinats

                if ids is not None:
                    aruco.drawDetectedMarkers(frame, corners, ids)

                    camera_pos_x_y = coordinates_gps_manager.coordinates_to_cartesian_mm(
                        camera_coordinats[0], camera_coordinats[1])

                    camera_height = GPS_height.get_interpolation_to_time(actual_time)[1] * 1000
                    camera_pos = (
                        camera_pos_x_y[0],
                        camera_pos_x_y[1],
                        camera_height
                    )

                    camera_rot = metadata.get_closed_rotation(actual_time, rotation)

                    for i in range(len(ids)):
                        img_points = corners[i][0].astype(np.float32)
                        success_solve_PNP, rvec, tvec = cv2.solvePnP(
                            aruco_object_points, img_points,
                            cam_inter_param.camera_matrix, cam_inter_param.dist_coeffs)

                        if not success_solve_PNP:
                            warnings.warn(f"solvePnP failed in frame {frame_counter}, {actual_time} s")
                            continue

                        marker_world = camera_transformation.transform_to_world(camera_pos, camera_rot, rvec, tvec)
                        aruco_coordinates = coordinates_gps_manager.cartesian_mm_to_coordinates(
                            marker_world[0], marker_world[1])

                        print("Różnica w pozycji: ", marker_world[0] - camera_pos[0],
                              marker_world[1] - camera_pos[1], marker_world[2] - camera_pos[2], " mm")
                        print(f"Znacznik {ids[i][0]} -> Pozycja w świecie : {marker_world[0] / 1000} m {marker_world[1] / 1000} m {marker_world[2]/1000} m, koordynaty : {aruco_coordinates[0]}° {aruco_coordinates[1]}°")
                        # print(f"Znacznik {ids[i][0]} -> koordynaty : {aruco_coordinates[0]}° {aruco_coordinates[1]}°, wysokość - ", (camera_height - marker_world[2])/1000 , "m")

                        if int(ids[i][0])  not in already_detected:
                            already_detected.add(int(ids[i][0]))
                            source_video_name = os.path.splitext(os.path.basename(video_path))[0]
                            folder_name = "aruco_photo/" + source_video_name
                            os.makedirs(folder_name, exist_ok=True)
                            cv2.imwrite(folder_name + "/Frame_" + str(ids[i][0]) + ".png", frame)


                        if int(ids[i][0]) not in detection_position:
                            detection_position[int(ids[i][0])] = []

                        detection_position[int(ids[i][0])].append((
                            marker_world[0],
                            marker_world[1],
                            marker_world[2],
                            aruco_coordinates[0],
                            aruco_coordinates[1]))

                show_window_begin = time.perf_counter()
                if is_window_shown:
                    resized_frame = cv2.resize(frame, window_size, interpolation=cv2.INTER_AREA)
                    cv2.imshow(window_name, resized_frame)

                    if (cv2.waitKey(1) & 0xFF == ord('q') or
                            cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1):
                        cap.release()
                        cv2.destroyAllWindows()
                        return 0
                show_window_end = time.perf_counter()
                show_window_time += show_window_end - show_window_begin

            pending_frames.clear()
            pending_times.clear()

    cap.release()
    cv2.destroyAllWindows()

    main_loop_stop_time = time.perf_counter()
    main_loop_time = main_loop_stop_time - main_loop_start_time

    print("cała pętla - {}, detect_markers {}, read_frame {}, show window".format(main_loop_time,
                                                                                  detect_markers_time,
                                                                                  read_frame_time,
                                                                                  show_window_time))
    print("detect_markers {} %, read_frame {} %, show_window {} %".format(100 * detect_markers_time / main_loop_time,
                                                                          100 * read_frame_time / main_loop_time,
                                                                          100 * show_window_time / main_loop_time))

    detection_position_array: Dict[int, np.ndarray] = {
        key: np.array(value) for key, value in detection_position.items()
    }

    for key, value in detection_position_array.items():
        print("Element ", key)
        print("Średnia ", np.mean(value, axis=0))
        print("Mediana ", np.median(value, axis=0), "\n\n")

    write_to_csv.create_csv_of_aruco_pos(detection_position_array, video_path)
    write_to_csv.create_csv_of_camera_pos(camera_pos_log_dict, video_path)

    return 0

if __name__ == '__main__':
    main()
