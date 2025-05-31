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

def save_flattened_nested_dict_to_csv(data, filename, slot_prefixes=None):
    num_slots = 3  # zakładamy, że każda krotka ma 3 sloty

    # Domyślne przedrostki, jeśli nie podano innych
    if slot_prefixes is None:
        slot_prefixes = [f"slot{i}" for i in range(num_slots)]
    elif len(slot_prefixes) != num_slots:
        raise ValueError(f"Musisz podać dokładnie {num_slots} przedrostków.")

    # Krok 1: Zbierz wszystkie możliwe klucze wewnętrzne z każdego slotu
    inner_keys_by_slot = [set() for _ in range(num_slots)]
    for tuple_of_dicts in data.values():
        for slot_index, inner_dict in enumerate(tuple_of_dicts):
            if inner_dict is not None:
                inner_keys_by_slot[slot_index].update(inner_dict.keys())

    # Posortuj klucze w każdym slocie
    inner_keys_by_slot = [sorted(keys) for keys in inner_keys_by_slot]

    # Krok 2: Zbuduj nagłówki CSV
    headers = ['ArUco id']
    for slot_index, keys in enumerate(inner_keys_by_slot):
        for key in keys:
            headers.append(f"{slot_prefixes[slot_index]}_{key}")

    # Krok 3: Zapisz dane do pliku CSV
    with open(filename, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(headers)

        for outer_key, tuple_of_dicts in data.items():
            row = [outer_key]
            for slot_index, keys in enumerate(inner_keys_by_slot):
                inner_dict = tuple_of_dicts[slot_index] if slot_index < len(tuple_of_dicts) else None
                for key in keys:
                    value = inner_dict.get(key) if inner_dict and key in inner_dict else ''
                    row.append(value)
            writer.writerow(row)

def main() -> int:
    root = tk.Tk()
    root.withdraw()

    base_file_path = filedialog.askopenfilename(
        initialdir="../outcome_archive",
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
        initialdir= "../outcome_archive",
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

    merged_dict: Dict[int, Tuple[Union[None, Dict], Union[None, Dict], Union[None, Dict]]] = dict()

    for key, values in base_dict.items():
        merged_dict[key] = (values, None, None)
        del merged_dict[key][0]["ArUco nr"]

    for key, values in compare_dict.items():
        if key in merged_dict:
            (values_base, _, _) = merged_dict[key]
            merged_dict[key] = (values_base, values, None)
        else:
            merged_dict[key] = (None, values, None)
        del merged_dict[key][1]["ArUco nr"]

    outcome_folder = "../outcome_compare_fille"
    file_name = "diff_" + base_file_name + "__" + compared_file_name
    save_flattened_nested_dict_to_csv(merged_dict, outcome_folder + "/" + file_name + ".csv", ["base", "compared", "diff"])

if __name__ == '__main__':
    main()