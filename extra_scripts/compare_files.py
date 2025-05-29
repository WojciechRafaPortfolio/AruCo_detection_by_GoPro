import os
import tkinter as tk
from tkinter import filedialog
import csv
from typing import Union, Dict, Tuple

def csv_to_dict(path, key_column):
    result = {}
    with open(path, mode='r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        for row in reader:
            key = row[key_column]
            result[key] = row
    return result

def main() -> int:
    root = tk.Tk()
    root.withdraw()

    base_file_path = filedialog.askopenfilename(
        title="Wybierz bazowy plik CSV",
        filetypes=[("CSV files", "*.csv")]
    )

    if base_file_path:
        print(f"Wybrano plik: {base_file_path}")
        if "aruco_pos_result_" not in base_file_path:
            raise Exception("Chose incorect file, file should include \'aruco_pos_result_\'")
    else:
        raise Exception("File wasn't chosen")
    base_file_name = os.path.splitext(os.path.basename(base_file_path))[0]

    compared_file_path = filedialog.askopenfilename(
        title="Wybierz porównywany plik CSV",
        filetypes=[("CSV files", "*.csv")]
    )
    if compared_file_path:
        print(f"Wybrano plik: {compared_file_path}")
        if "aruco_pos_result_" not in compared_file_path:
            raise Exception("Chose incorect file, file should include \'aruco_pos_result_\'")
    else:
        raise Exception("File wasn't chosen")
    compared_file_name = os.path.splitext(os.path.basename(compared_file_path))[0]

    base_dict = csv_to_dict(base_file_path, 'ArUco nr')
    compare_dict = csv_to_dict(compared_file_path, 'ArUco nr')

    print("Elo")
    base_values_nr = len(next(iter(base_dict.values())))
    compare_values_nr = len(next(iter(compare_dict.values())))
    if base_values_nr != compare_values_nr:
        raise Exception("CSV file don't have the same number of parameters {} {}". format(base_values_nr, compare_values_nr))

    values_nr = base_values_nr

    merged_dict: Dict[int, Tuple[Union[None, Dict], Union[None, Dict], Union[None, Dict]]] = Dict()

    for key, values in enumerate(base_dict):
        merged_dict[key] = (values, None, None)

    for key, values in enumerate(base_dict):
        if key in merged_dict:
            (values_base, _, _) = merged_dict[key]
            merged_dict[key] = (values_base, values, None)
        else:
            merged_dict[key] = (None, values, None)



if __name__ == '__main__':
    main()