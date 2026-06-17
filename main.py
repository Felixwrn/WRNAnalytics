import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from tkinter import filedialog
import pandas as pd
import threading
import time
import serial  # Wichtig für deine Hardware

# Design-Konfiguration
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class WRNAnalytics(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("WRN Analytics")
        self.geometry("1100x750")

        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        self.btn_csv = ctk.CTkButton(self.sidebar, text="CSV Datei öffnen", command=self.load_csv)
        self.btn_csv.pack(pady=20, padx=20)

        self.btn_start = ctk.CTkButton(self.sidebar, text="Live Daten Starten", fg_color="green", command=self.toggle_live)
        self.btn_start.pack(pady=10, padx=20)

        # Tabview
        self.tabview = ctk.CTkTabview(self, width=800, height=600)
        self.tabview.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.tab_graph = self.tabview.add("Graph")
        self.tab_data = self.tabview.add("Rohdaten")
        self.grid_columnconfigure(1, weight=1)

        # Graph Setup
        plt.style.use('dark_background')
        self.fig, self.ax = plt.subplots(figsize=(7, 5))
        self.fig.patch.set_facecolor('black')
        self.ax.set_facecolor('black')

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.tab_graph)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        self.table = ctk.CTkScrollableFrame(self.tab_data)
        self.table.pack(fill="both", expand=True)

        self.is_live = False
        self.x_data, self.y_data = [], []

    def toggle_live(self):
        self.is_live = not self.is_live
        if self.is_live:
            self.btn_start.configure(text="Stop", fg_color="red")
            self.tabview.set("Graph")
            self.x_data, self.y_data = [], [] # Reset
            threading.Thread(target=self.live_loop, daemon=True).start()
        else:
            self.btn_start.configure(text="Live Daten Starten", fg_color="green")

    def live_loop(self):
        # Hier den Port einstellen (z.B. '/dev/tty.usbmodem14101')
        port = '/dev/tty.usbmodem14101'
        try:
            ser = serial.Serial(port, 115200, timeout=1)
        except:
            ser = None

        count = 0
        while self.is_live:
            val = 0 # Standardwert bei "nichts angeschlossen"

            # ECHTE DATENABFRAGE
            if ser and ser.in_waiting > 0:
                try:
                    line = ser.readline().decode('utf-8').strip()
                    val = float(line)
                except:
                    val = 0

            self.x_data.append(count)
            self.y_data.append(val)
            self.update_graph(self.x_data[-20:], self.y_data[-20:])
            count += 1
            time.sleep(0.5) # Messintervall

    def load_csv(self):
        self.is_live = False
        self.btn_start.configure(text="Live Daten Starten", fg_color="green")
        file_path = filedialog.askopenfilename(filetypes=[("CSV Dateien", "*.csv")])
        if file_path:
            df = pd.read_csv(file_path)
            self.update_graph(df.iloc[:, 0], df.iloc[:, 1])

            for widget in self.table.winfo_children(): widget.destroy()
            for i, row in df.head(100).iterrows():
                ctk.CTkLabel(self.table, text=str(list(row)), text_color="white").pack(anchor="w")
            self.tabview.set("Rohdaten")

    def update_graph(self, x, y):
        self.ax.clear()
        self.ax.set_facecolor('black')
        self.ax.plot(x, y, color="white", linewidth=2)
        self.ax.tick_params(axis='x', colors='white')
        self.ax.tick_params(axis='y', colors='white')
        self.ax.spines['bottom'].set_color('white')
        self.ax.spines['left'].set_color('white')
        self.canvas.draw()

if __name__ == "__main__":
    app = WRNAnalytics()
    app.mainloop()