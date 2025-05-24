import csv
from typing import Dict
import numpy as np


def create_csv(data: Dict):
    # file_name = input("Podaj nazwę pliku CSV: ").strip()
    file_name = "csv_result"

    with open(("outcome/" + file_name + ".csv"),
              mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)

        writer.writerow(["ArUco nr",
                         "Srednia x", "Srednia y", "Srednia z",
                         "Mediana x", "Mediana y", "Mediana z",
                         "Ilość detekcji"])

        for key, value in data.items():
            mean = np.mean(value, axis=0)
            median = np.median(value, axis=0)
            writer.writerow([key,
                             mean[0], mean[1], mean[2],
                             median[0], median[1], median[2],
                             value.shape[0]])

        print("Dane zostaly zapisane do pliku CSV: ", file_name + ".csv")