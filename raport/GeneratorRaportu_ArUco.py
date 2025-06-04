
from docx import Document
import pandas as pd
import os
from docx.shared import Inches
from docx2pdf import convert
import glob

def podmien_teksty_w_raporcie(sciezka_szablonu, dane, sciezka_wyjscia):
    doc = Document(sciezka_szablonu)

    for paragraf in doc.paragraphs:
        for klucz, wartosc in dane.items():
            if klucz in paragraf.text:
                paragraf.text = paragraf.text.replace(klucz, wartosc)

    for tabela in doc.tables:
        for wiersz in tabela.rows:
            for komorka in wiersz.cells:
                for klucz, wartosc in dane.items():
                    if klucz in komorka.text:
                        komorka.text = komorka.text.replace(klucz, wartosc)

    doc.save(sciezka_wyjscia)
    print(f"Raport zapisany do: {sciezka_wyjscia}")




def uzupelnij_tabele_aruco(sciezka_csv, sciezka_docx_we, sciezka_docx_wy, folder_ze_zdjeciami="aruco_photo", indeks_poczatkowy=3):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    wiersze_start = 1
    wiersze_do_nadpisania = 2

    def dodaj_obramowania_do_komorki(cell):
        tc = cell._tc
        tcPr = tc.get_or_add_tcPr()
        borders = OxmlElement('w:tcBorders')

        for edge in ('top', 'left', 'bottom', 'right'):
            edge_element = OxmlElement(f'w:{edge}')
            edge_element.set(qn('w:val'), 'single')
            edge_element.set(qn('w:sz'), '4')
            edge_element.set(qn('w:space'), '0')
            edge_element.set(qn('w:color'), '000000')
            borders.append(edge_element)

        tcPr.append(borders)

    csv_files = glob.glob(os.path.join(sciezka_csv, "*.csv"))
    latest_csv = max(csv_files, key=os.path.getmtime)

    df = pd.read_csv(latest_csv)
    doc = Document(sciezka_docx_we)
    print(f"Wczytano plik: {latest_csv}")
    print(df.head())

    target_table = None
    for table in doc.tables:
        if "ZAWARTOŚĆ" in table.cell(0, 1).text.upper():
            target_table = table
            break

    if not target_table:
        raise ValueError("Nie znaleziono tabeli z nagłówkiem 'ZAWARTOŚĆ'.")

    wzorcowy_wiersz = target_table.rows[1]
    index = indeks_poczatkowy

    for _, row in df.iterrows():
        if int(row.get("diff_detected_by_both", 0)) != 1:
            continue

        aruco_id = int(row["ArUco id"])
        zawartosc = str(aruco_id)
        lat = round(row["base_Mediana dl. geo."], 6)
        lon = round(row["base_Mediana szer. geo."], 6)
        lokalizacja = f"LAT {lat},\nLONG {lon}"
        zmiana_lokalizacji = "TAK" if int(row.get("diff_Prog roznicy odleglosci", 0)) == 1 else "NIE"

        # Tolerancja lokalizacji
        tolerancja = 0.00001
        aktualna_lokalizacja = (lat, lon)

        # Szukamy znaczników w tej samej lokalizacji z tolerancją
        wystapienia_w_lokalizacji = df[
            (df["ArUco id"] != aruco_id) &
            (abs(df["base_Mediana dl. geo."] - lat) <= tolerancja) &
            (abs(df["base_Mediana szer. geo."] - lon) <= tolerancja)
            ]

        zmiana_zawartosci = "TAK" if not wystapienia_w_lokalizacji.empty else "NIE"

        if index - indeks_poczatkowy < wiersze_do_nadpisania:
            nowy_wiersz = target_table.rows[wiersze_start + (index - indeks_poczatkowy)]
        else:
            nowy_wiersz = target_table.add_row()

        dane_wiersza = [str(index), zawartosc, lokalizacja, zmiana_lokalizacji, zmiana_zawartosci]

        from docx.enum.table import WD_ALIGN_VERTICAL
        from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

        for i, tekst in enumerate(dane_wiersza):
            nowa_komorka = nowy_wiersz.cells[i]
            wzorcowa_komorka = wzorcowy_wiersz.cells[i]

            nowa_komorka.text = ""
            nowa_komorka.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

            paragraph = nowa_komorka.paragraphs[0]
            paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER


            for run in wzorcowa_komorka.paragraphs[0].runs:
                nowy_run = paragraph.add_run(tekst)
                nowy_run.font.name = run.font.name
                nowy_run.font.size = run.font.size
                break  # pierwszy run wystarczy

        image_filename = f"Frame_{aruco_id}.jpg"
        image_path = os.path.join(folder_ze_zdjeciami, image_filename)

        if os.path.exists(image_path):
            paragraph = nowy_wiersz.cells[5].paragraphs[0]
            run = paragraph.add_run()
            run.add_picture(image_path, width=Inches(0.6))
            nowy_wiersz.cells[5].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            nowy_wiersz.cells[5].paragraphs[0].alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

        paragraph = nowy_wiersz.cells[6].add_paragraph()
        paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        run = paragraph.add_run("+/-")

        # Skopiowanie czcionki z komórki wzorcowej (kolumna 6)
        wzorcowy_run = wzorcowy_wiersz.cells[1].paragraphs[0].runs[0]
        run.font.name = wzorcowy_run.font.name
        run.font.size = wzorcowy_run.font.size

        for komorka in nowy_wiersz.cells:
            dodaj_obramowania_do_komorki(komorka)



        index += 1

    doc.save(sciezka_docx_wy)
    print(f"Tabela ArUco uzupełniona i zapisano do: {sciezka_docx_wy}")

def wczytaj_dane_od_uzytkownika():
    data_godzina = input("📅 Podaj datę i godzinę rozpoczęcia misji (np. 29/03/2025, 23:55:00): ")
    nr_misji = input("🔢 Podaj numer misji (np. 01, 02...): ")
    czas_lotu = input("⏱️ Podaj czas trwania lotu (np. 12:45): ")
    stan_baterii_start = input("🔋 Podaj stan baterii przed wykonaniem lotu (np. 95% / 16.8V): ")
    stan_baterii_koniec = input("🔋 Podaj stan baterii po zakończeniu lotu (np. 95% / 16.8V): ")
    Kp_index = input("☀️️ Podaj wartość Indeksu Kp: ")

    return {
        "[DD/MM/RRRR, GG:MM:SS]": data_godzina,
        "[ZERO] [01] [02] [03] ": f"[{nr_misji}]",
        "[MM:SS]": czas_lotu,
        "[BAT_START]": stan_baterii_start,
        "[BAT_KONIEC]": stan_baterii_koniec,
        "[X Kp]": Kp_index
    }




dane_wejsciowe = {
    "[Nazwa zespołu / email]" : "AGH Solar Plane, kontakt@solarplane.agh.edu.pl",
    "[Imię Nazwisko, nr komórki]" : "Kajetan Bilski, 883294610",
}

dane_wejsciowe.update(wczytaj_dane_od_uzytkownika())

podmien_teksty_w_raporcie("wzor.docx", dane_wejsciowe, "Raport.docx")

uzupelnij_tabele_aruco(
    sciezka_csv=r"C:\Users\Robert\PycharmProjects\Kody_ArUco_itp_Droniada_2025-master\outcome_archive_aruco_pos",
    sciezka_docx_we="Raport.docx",
    sciezka_docx_wy="Raport_ArUco_final.docx",
    folder_ze_zdjeciami="aruco_photo",
    indeks_poczatkowy=1
)

convert("Raport_ArUco_final.docx","Raport_inspekcja.pdf")
os.startfile("Raport_inspekcja.pdf")