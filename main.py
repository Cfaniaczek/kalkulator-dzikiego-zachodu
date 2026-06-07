import tkinter as tk
from tkinter import ttk
import math
import json
import os

# Nazwa pliku do zapisywania danych na dysku
DATA_FILE = "kalkulator_data.json"

class WildGunsCalc:
    def __init__(self, root):
        self.root = root
        self.root.title("🤠 Kalkulator Dzikiego Zachodu")
        self.root.update_idletasks()
        self.root.configure(bg="#fdfaf4")
        self.root.resizable(False, False)

        # Baza danych pól tekstowych
        self.fields = {}
        
        # Stylizacja elementów
        self.style = ttk.Style()
        self.style.theme_use('default')
        self.style.configure('TLabel', background='#fdfaf4', foreground='#4e3629', font=('Arial', 9, 'bold'))
        
        # GŁÓWNY KONTENER
        main_frame = tk.Frame(root, bg="#fdfaf4", padx=15, pady=15)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Aś TODO: Ja bym rozwazyla zrobienie osobnych klas dla sekcji a juz na pewno 
        # dla przycisków chociaz to bardziej w formie co mozna dodac dla przejrzystosci

        # --- SEKCJA 1: KALKULATOR MARSZU ---
        title1 = tk.Label(main_frame, text="🤠 KALKULATOR DZIKIEGO ZACHODU", bg="#fdfaf4", fg="#8b4513", font=('Arial', 11, 'bold'))
        title1.pack(fill=tk.X, pady=(0, 2))
        divider1 = tk.Frame(main_frame, height=2, bg="#cd853f")
        divider1.pack(fill=tk.X, pady=(0, 10))

        # Kontener na dwie kolumny (Osada A i Osada B)
        village_frame = tk.Frame(main_frame, bg="#fdfaf4")
        village_frame.pack(fill=tk.X, pady=5)

        # Kolumna 1: Osada A
        col1 = tk.Frame(village_frame, bg="#fdfaf4")
        col1.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        tk.Label(col1, text="Osada A", fg="#8b4513", font=('Arial', 9, 'bold'), bg="#fdfaf4").pack(pady=2)
        self.create_counter_row(col1, "X:", "x1", "0")
        self.create_counter_row(col1, "Y:", "y1", "0")

        # Kolumna 2: Osada B
        col2 = tk.Frame(village_frame, bg="#fdfaf4")
        col2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0))
        tk.Label(col2, text="Osada B", fg="#8b4513", font=('Arial', 9, 'bold'), bg="#fdfaf4").pack(pady=2)
        self.create_counter_row(col2, "X:", "x2", "0")
        self.create_counter_row(col2, "Y:", "y2", "0")

        # Prędkość pod kolumnami
        speed_frame = tk.Frame(main_frame, bg="#fdfaf4")
        speed_frame.pack(fill=tk.X, pady=5)
        self.create_counter_row(speed_frame, "Prędkość:", "speed", "10", wide=True)

        # Przycisk 1
        btn_calc = tk.Button(main_frame, text="Oblicz czas marszu", bg="#5c4033", fg="white", font=('Arial', 9, 'bold'), relief=tk.FLAT, command=self.calculate_distance)
        btn_calc.pack(fill=tk.X, pady=5)
        
        # NAPRAWIONE: Zmiana parametrów odstępów tekstowych na uniwersalne padx i pady
        self.result_label = tk.Label(main_frame, text="Wpisz koordynaty i oblicz", bg="#e9ecef", fg="#333", font=('Arial', 9, 'bold'), borderwidth=1, relief="solid", padx=6, pady=6)
        self.result_label.pack(fill=tk.X, pady=5)

        # --- SEKCJA 2: IDENTYFIKACJA WOJSKA ---
        title2 = tk.Label(main_frame, text="🔍 IDENTYFIKACJA WOJSKA", bg="#fdfaf4", fg="#8b4513", font=('Arial', 10, 'bold'))
        title2.pack(fill=tk.X, pady=(15, 2))
        divider2 = tk.Frame(main_frame, height=2, bg="#cd853f")
        divider2.pack(fill=tk.X, pady=(0, 10))

        time_frame = tk.Frame(main_frame, bg="#fdfaf4")
        time_frame.pack(fill=tk.X, pady=5)
        
        self.create_counter_row(time_frame, "Godziny:", "match-h", "0", wide=True)
        self.create_counter_row(time_frame, "Minuty:", "match-m", "00", wide=True, loop=True)
        self.create_counter_row(time_frame, "Sekundy:", "match-s", "00", wide=True, loop=True)

        # Przycisk 2
        btn_detect = tk.Button(main_frame, text="Wykryj rodzaj wojska", bg="#cd853f", fg="white", font=('Arial', 9, 'bold'), relief=tk.FLAT, command=self.detect_speed)
        btn_detect.pack(fill=tk.X, pady=5)

        # NAPRAWIONE: Zmiana parametrów odstępów tekstowych na uniwersalne padx i pady
        self.detect_label = tk.Label(main_frame, text="Wpisz czas ataku/wsparcia", bg="#f5deb3", fg="#5c4033", font=('Arial', 9, 'bold'), borderwidth=1, relief="solid", padx=6, pady=6)
        self.detect_label.pack(fill=tk.X, pady=5)

        # Wczytaj dane i przelicz na starcie
        self.load_data()
        self.calculate_distance()
        self.detect_speed()

    def create_counter_row(self, parent, label_text, field_id, default_val, wide=False, loop=False):
        row = tk.Frame(parent, bg="#f5deb3", bd=1, relief="solid")
        row.pack(fill=tk.X, pady=2)

        lbl = tk.Label(row, text=label_text, bg="#f5deb3", fg="#5c4033", font=('Arial', 8, 'bold'), anchor="w")
        lbl.pack(side=tk.LEFT, padx=5, fill=tk.X)

        ctrls = tk.Frame(row, bg="#f5deb3")
        ctrls.pack(side=tk.RIGHT, padx=2)

        def step_val(delta):
            try:
                val = int(entry.get())
            except ValueError:
                val = 0
            
            if loop:
                val += delta
                if val > 59: val = 0
                if val < 0: val = 59
                entry.delete(0, tk.END)
                entry.insert(0, f"{val:02d}")
            else:
                if (field_id == "match-h" or field_id == "speed") and val + delta < 0:
                    return
                val += delta
                entry.delete(0, tk.END)
                entry.insert(0, str(val))
            self.save_data()

        btn_down = tk.Button(ctrls, text="-", width=2, height=1, bg="#cd853f", fg="white", font=('Arial', 8, 'bold'), relief=tk.FLAT, command=lambda: step_val(-1))
        btn_down.pack(side=tk.LEFT, padx=1, pady=1)

        width_size = 7 if wide else 5
        entry = tk.Entry(ctrls, width=width_size, justify="center", font=('Arial', 9, 'bold'), bd=1)
        entry.insert(0, default_val)
        entry.pack(side=tk.LEFT, padx=1, pady=1)
        self.fields[field_id] = entry

        btn_up = tk.Button(ctrls, text="+", width=2, height=1, bg="#cd853f", fg="white", font=('Arial', 8, 'bold'), relief=tk.FLAT, command=lambda: step_val(1))
        btn_up.pack(side=tk.LEFT, padx=1, pady=1)

        entry.bind("<KeyRelease>", lambda e: self.save_data())
        entry.bind("<MouseWheel>", lambda e: step_val(1 if e.delta > 0 else -1))

    def save_data(self):
        data = {key: entry.get() for key, entry in self.fields.items()}
        with open(DATA_FILE, "w") as f:
            json.dump(data, f)

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f:
                    data = json.load(f)
                    for key, val in data.items():
                        if key in self.fields:
                            self.fields[key].delete(0, tk.END)
                            self.fields[key].insert(0, val)
            except:
                pass

    def calculate_distance(self):
        try:
            x1 = float(self.fields["x1"].get() or 0)
            y1 = float(self.fields["y1"].get() or 0)
            x2 = float(self.fields["x2"].get() or 0)
            y2 = float(self.fields["y2"].get() or 0)
            speed = float(self.fields["speed"].get() or 0)
        except ValueError:
            return

        if speed <= 0:
            self.result_label.config(text="Prędkość musi być większa od 0!", fg="red")
            return

        distance = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
        total_hours = distance / speed

        hours = int(total_hours)
        total_minutes = (total_hours - hours) * 60
        minutes = int(total_minutes)
        seconds = round((total_minutes - minutes) * 60)

        if seconds == 60:
            minutes += 1
            seconds = 0
        if minutes == 60:
            hours += 1
            minutes = 0

        self.result_label.config(
            text=f"Odległość: {distance:.2f} pól\nCzas drogi: {hours:02d}:{minutes:02d}:{seconds:02d}",
            fg="#333"
        )

    def detect_speed(self):
        try:
            x1 = float(self.fields["x1"].get() or 0)
            y1 = float(self.fields["y1"].get() or 0)
            x2 = float(self.fields["x2"].get() or 0)
            y2 = float(self.fields["y2"].get() or 0)
            h = float(self.fields["match-h"].get() or 0)
            m = float(self.fields["match-m"].get() or 0)
            s = float(self.fields["match-s"].get() or 0)
        except ValueError:
            return

        total_hours = h + (m / 60) + (s / 3600)
        distance = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)

        if total_hours <= 0 or distance == 0:
            self.detect_label.config(text="Podaj koordynaty obu osad oraz czas!")
            return

        calculated_speed = distance / total_hours
        unit_type = self.identyfikuj_jednostke_wild_guns_wlasne(calculated_speed)

        self.detect_label.config(
            text=f"Wyliczona prędkość: {calculated_speed:.2f} pól/h\n Zbliża się {unit_type}"
        )

    def identyfikuj_jednostke_wild_guns_wlasne(self, speed):
        if speed >= 16.5: 
            return "No chyba qrwa samolot !)"
        if 15.5 <= speed < 16.5: 
            return "Kowboj / Zwiad)"
        if 13.5 <= speed < 15.5: 
            return "Zawadiaka / Kabany / Konkwa"
        if 12.5 <= speed < 13.5: 
            return "Zwiad Irokezów"
        if 10.5 <= speed < 11.5: 
            return "Szturmy"
        if 9.5 <= speed < 10.5: 
            return "Łucznik konny"
        if 6.5 <= speed < 7.5: 
            return "Gitary / Łucznik / Toporki"
        if 5.5 <= speed < 6.5: 
            return "Najemnik / Snajper / Pączek / Strzelec"
        if 4.5 <= speed < 5.5: 
            return "Farmer / Rewolwerowiec / Osadnik / !! WÓZEK Kowboi!!"
        if 3.5 <= speed < 4.5: 
            return "Podpalacz / Bombolero / Strzałowy / !! WÓZEK Mex lub Apaczy !!"
        if 2.5 < speed < 3.5: 
            return "Armaty / Ognista strzała"
        if speed <= 2.5: 
            return "No chyba oddział Wojowniczych Żółwi Ninja !!"
        
        return "Nie ma takich żołnierzy."

if __name__ == "__main__":
    root = tk.Tk()
    app = WildGunsCalc(root)
    root.mainloop()