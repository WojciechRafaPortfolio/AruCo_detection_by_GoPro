Film źródłwy był wyknany przy wykorzystaniu opcji największego przybliżenia.

"take_photo.py"

Skrypt pozwala na zrobienie wygodnych zrzutów ekranu na podstawie filmu zapisanego w folderze "main_folder", podfolder "camera_name". Po uruchomieniu się skryptu wyniki w postaci zdjęć zostaną zapisane w tym samym folderze.
Aby wykonać zdjęcie należy wcisnąć przycisk "s".
W celu polepszenia jakości kalibracji zaleca się ręczne usunięcie nieostrych zdjęć.

"calibration.py"

Funkcja ta pozwala na wykonanie macierzy parametrów wewnętrznych (https://en.wikipedia.org/wiki/Camera_matrix) kamery na podstawie zbioru zdjęć tablicy kalibracyjnej. Do prawidłowego działania należy ustawić następujące parametry:
+ p_x i p_y - ilość rogów pól tablicy w osi x i y (ilość pól jest o 1 większa)
+ camera_name - decyduje o nazwie plików wynikowych
+ square_size - rozmiar pola tablicy kalibracyjnej w mm
+ images_folder
+ display_points - pozwala na podgląd działania algorytmu