from typing import Dict, Tuple, List

import cv2
import cv2.aruco as aruco

import subprocess
import json


import numpy as np

# import read_metadata
import camera_transformation
import metadata
import write_to_csv

# video_path = 'Fimy_do_programu/PXL_20250512_214032287.mp4'
# video_path = 'Fimy_do_programu/Krotki_film_jeden_kod.mp4'
# video_path = 'big_files/NightSEt1-Hero12-LOGEnabled-GX010055.MP4'
# video_path = 'big_files/NightSet1-Hero12-GX010014.MP4'
# video_path = 'big_files/100GOPRO/GX010001.MP4'
video_path = 'big_files/100GOPRO/GX010018.MP4'
# video_path = 'Fimy_do_programu/GX010010.MP4'
window_name = "Detekcja_kodow_ArUco"

marker_length = 0.1  # 100 mm, aruco size

# ArUco dictionary type
aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_4X4_50)

# detecion parameters
parameters = aruco.DetectorParameters()

detector = aruco.ArucoDetector(aruco_dict, parameters)

def main() -> int:
    # metadata.read_telemetry(video_path)   # temporary comment out

    camera_pos = [0, 0, 0]
    camera_rot = [0, 0, 0]

    detection_position: Dict[int, List[Tuple[float, float, float]]] = {}

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        raise Exception('Cannot open video file')
        exit()

    while True:
        ret, frame = cap.read()
        if not ret:
            break  # Koniec filmu

        # Arucu detecion
        corners, ids, rejected = detector.detectMarkers(frame)

        if ids is not None:
            # Draw detected
            aruco.drawDetectedMarkers(frame, corners, ids)

            rvecs, tvecs, _ = cv2.aruco.estimatePoseSingleMarkers(corners, marker_length,
                                                                       camera_transformation.camera_matrix,
                                                                       camera_transformation.dist_coeffs)
            for i in range(len(ids)):
                rvec = rvecs[i][0]
                tvec = tvecs[i][0]

                # Transformation to world parameter
                marker_world = camera_transformation.transform_to_world(camera_pos, camera_rot, rvec, tvec)

                print(f"Znacznik {ids[i][0]} -> Pozycja w świecie: {marker_world}")

                if int(ids[i][0]) not in detection_position:
                    detection_position[int(ids[i][0])] = []

                detection_position[int(ids[i][0])].append((marker_world[0], marker_world[1], marker_world[2]))

        resized_frame = cv2.resize(frame, (450, 250), interpolation=cv2.INTER_AREA)
        cv2.imshow(window_name, resized_frame)

        if (cv2.waitKey(1) & 0xFF == ord('q') or
                cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1):
            break

    cap.release()
    cv2.destroyAllWindows()

    detection_position_array: Dict[int, np.array] = {}

    for key, value in detection_position.items():
        detection_position_array[key] = np.array(value)

    for key, value in detection_position_array.items():
        print("Element ", key)
        print("Średnia ", np.mean(value, axis=0))
        print("Mediana ", np.median(value, axis=0), "\n\n")

    write_to_csv.create_csv(detection_position_array)

    return 0

if __name__ == '__main__':
    main()






