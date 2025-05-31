import csv
import os
from typing import Dict, Tuple
import numpy as np
import shutil
from datetime import datetime

def create_csv_of_aruco_pos(data: Dict, source_video_path: str):
    # file_name = input("Podaj nazwę pliku CSV: ").strip()
    file_name = "aruco_pos_result"

    outcome_path = "outcome/" + file_name + ".csv"
    with open(outcome_path,
              mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)

        writer.writerow(["ArUco nr",
                         "Srednia x", "Srednia y", "Srednia z", "Srednia szer. geo.", "Srednia dl. geo.",
                         "Mediana x", "Mediana y", "Mediana z", "Mediana szer. geo.", "Mediana dl. geo.",
                         "Ilość detekcji"])

        for key, value in data.items():
            mean = np.mean(value, axis=0)
            median = np.median(value, axis=0)
            writer.writerow([key,
                             mean[0], mean[1], mean[2], mean[3], mean[4],
                             median[0], median[1], median[2], median[3], median[4],
                             value.shape[0]])

        print("Dane zostaly zapisane do pliku CSV: ", file_name + ".csv")

    source_video_name = os.path.splitext(os.path.basename(source_video_path))[0]
    outcome_path_archive = "outcome_archive_aruco_pos/" + file_name + "_" + source_video_name + datetime.now().strftime('_%Y-%m-%d_%H-%M') +".csv"
    shutil.copy2(outcome_path, outcome_path_archive)

def create_csv_of_camera_pos(camera_pod: Dict[float, Tuple[float, float]], source_video_path: str):
    file_name = "camera_pos"

    outcome_path = "outcome/" + file_name + ".csv"
    with open(outcome_path,
              mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)

        writer.writerow(["Czas", "Szer. geo.", "Dl. geo."])

        for key_time, value_position in camera_pod.items():
            (longitude, latitude) = value_position
            writer.writerow([key_time, latitude, longitude])

    source_video_name = os.path.splitext(os.path.basename(source_video_path))[0]
    outcome_path_archive = "outcome_archive_camera_pos/" + file_name + source_video_name + "_" + datetime.now().strftime('_%Y-%m-%d_%H-%M') +".csv"
    shutil.copy2(outcome_path, outcome_path_archive)