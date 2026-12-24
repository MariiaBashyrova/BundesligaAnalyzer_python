import tkinter as tk
from tkinter import ttk
from tkinter import font
from services.datenbank_service import DatenbankService
from services.openligadb_service import OpenLigaDBService
from models.liga import Liga
from models.wettbewerb import Wettbewerb
from models.mannschaft import Mannschaft
from models.spiel import Spiel
from concurrent.futures import ThreadPoolExecutor
from ui.spiele_tab import SpieleTab
from ui.tabelle_tab import TabelleTab
from ui.vergleich_tab import VergleichTab

class Hauptfenster(tk.Tk):

    def __init__(self):
        super().__init__()
        self.db = DatenbankService()
        self.api = OpenLigaDBService()
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.ligen: list[Liga] = []
        self.wettbewerbe: list[Wettbewerb] = []

        self.wettbewerb: Wettbewerb | None = None
        self.mannschaften: list[Mannschaft] = []
        self.spiele: list[Spiel] = []

        self.title("Bundesliga Analyzer 2.0")
        self.iconbitmap("assets/app.ico")
        self.geometry("1100x550")
        self.minsize(900, 450)
        self._stil_konfigurieren()

        self.wettbewerb = None
        self.mannschaften = []
        self.spiele = []

        self._auswahlleiste_erstellen()
        self._registerkarten_erstellen()
        self._statusleiste_erstellen()
        self._ligen_laden()

    def _auswahlleiste_erstellen(self):
        frame = ttk.Frame(self, padding=10)
        frame.pack(fill="x")

        ttk.Label(frame, text="Liga:").pack(side="left")

        self.liga_combo = ttk.Combobox(frame, state="readonly", width=20)
        self.liga_combo.pack(side="left", padx=(5, 20))
        self.liga_combo.bind("<<ComboboxSelected>>", self._liga_gewechselt)

        ttk.Label(frame, text="Saison:").pack(side="left")

        self.saison_combo = ttk.Combobox(frame, state="readonly", width=15)
        self.saison_combo.pack(side="left", padx=(5, 20))
        self.saison_combo.bind("<<ComboboxSelected>>", self._saison_gewechselt)

        self.aktualisieren_button = ttk.Button(frame, text="Aktualisieren")
        self.aktualisieren_button.pack(side="left")
        self.aktualisieren_button.configure(command=self._aktualisieren)

    def _registerkarten_erstellen(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=5)

        self.spiele_tab = SpieleTab(self.notebook, self.executor)
        self.tabelle_tab = TabelleTab(self.notebook, self.executor)
        self.vergleich_tab = VergleichTab(self.notebook)

        self.notebook.add(self.spiele_tab, text="Spiele")
        self.notebook.add(self.tabelle_tab, text="Tabelle & Prognose")
        self.notebook.add(self.vergleich_tab, text="Vergleich")

    def _statusleiste_erstellen(self):
        self.status = tk.StringVar(value="Bereit")

        ttk.Label(self, textvariable=self.status, relief="sunken",
                  anchor="w", padding=5).pack(side="bottom", fill="x")

    def _ligen_laden(self):
        self.ligen = self.api.ligen_laden()
        self.liga_combo["values"] = [liga.name for liga in self.ligen]

        if self.ligen:
            self.liga_combo.current(0)
            self._liga_gewechselt()   

    def _liga_gewechselt(self, event=None):
        liga = self.ligen[self.liga_combo.current()]

        self.saison_combo.set("")
        self.saison_combo["values"] = []

        self.liga_combo.configure(state="disabled")
        self.saison_combo.configure(state="disabled")
        self.aktualisieren_button.configure(state="disabled")

        self.status.set("Saisons werden geladen ...")

        future = self.executor.submit(self._wettbewerbe_laden, liga)
        self._saisons_pruefen(future)        

    def _wettbewerbe_laden(self, liga: Liga) -> list[Wettbewerb]:
        try:
            return self.api.wettbewerbe_laden(liga)
        except Exception:
            return self.db.wettbewerbe_laden(liga.id)   

    def _saisons_pruefen(self, future):
        if not future.done():
            self.after(100, self._saisons_pruefen, future)
            return

        try:
            self.wettbewerbe = future.result()
            self.wettbewerbe.sort(key=lambda w: w.saison.jahr, reverse=True)

            self.saison_combo["values"] = [
                w.saison.bezeichnung for w in self.wettbewerbe
            ]

            if self.wettbewerbe:
                self.saison_combo.current(0)
                self.status.set("Saisons geladen")
            else:
                self.status.set("Keine Saisons verfügbar")

        except Exception as ex:
            self.status.set(f"Fehler: {ex}")

        finally:
            self.liga_combo.configure(state="readonly")
            self.saison_combo.configure(state="readonly")
            self.aktualisieren_button.configure(state="normal")    
        if self.saison_combo.current() >= 0:
            self._daten_laden()

    def _saison_gewechselt(self, event=None):
        self._daten_laden()

    def _aktualisieren(self):
        self._daten_laden(aktualisieren=True)        

    def _daten_laden(self, aktualisieren: bool = False):
        index = self.saison_combo.current()

        if index < 0:
            return

        wettbewerb = self.wettbewerbe[index]

        self.liga_combo.configure(state="disabled")
        self.saison_combo.configure(state="disabled")
        self.aktualisieren_button.configure(state="disabled")

        self.status.set("Wettbewerbsdaten werden geladen ...")

        future = self.executor.submit(
            self._wettbewerbsdaten_laden, wettbewerb, aktualisieren
        )

        self._daten_pruefen(future) 

    def _wettbewerbsdaten_laden(self, wettbewerb: Wettbewerb, aktualisieren: bool):
        if aktualisieren or not self.db.wettbewerbsdaten_vorhanden(wettbewerb):
            mannschaften = self.api.mannschaften_laden(wettbewerb)
            spiele = self.api.spiele_laden(wettbewerb)

            self.db.wettbewerbsdaten_speichern(wettbewerb, mannschaften, spiele)

            quelle = "OpenLigaDB"
        else:
            mannschaften = self.db.mannschaften_laden(wettbewerb)
            spiele = self.db.spiele_laden(wettbewerb)

            quelle = "Lokale Datenbank"

        return wettbewerb, mannschaften, spiele, quelle       

    def _daten_pruefen(self, future):
        if not future.done():
            self.after(100, self._daten_pruefen, future)
            return

        try:
            self.wettbewerb, self.mannschaften, self.spiele, quelle = future.result()
            self.spiele_tab.daten_setzen(self.spiele)
            self.tabelle_tab.daten_setzen(self.wettbewerb, self.mannschaften, self.spiele)
            self.vergleich_tab.daten_setzen(self.wettbewerb, self.mannschaften, self.spiele)
            self.status.set(
                f"{quelle} | "
                f"{len(self.mannschaften)} Mannschaften | "
                f"{len(self.spiele)} Spiele"
            )

        except Exception as ex:
            self.wettbewerb = None
            self.mannschaften = []
            self.spiele = []
            self.spiele_tab.daten_setzen([])
            self.status.set(f"Fehler beim Laden: {ex}")
            self.tabelle_tab.daten_setzen(None, [], [])
            self.vergleich_tab.daten_setzen(None, [], [])
        finally:
            self.liga_combo.configure(state="readonly")
            self.saison_combo.configure(state="readonly")
            self.aktualisieren_button.configure(state="normal")

    def _stil_konfigurieren(self):
        for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont"):
            font.nametofont(name).configure(size=11)

        style = ttk.Style(self)

        style.configure("Treeview", font=("Segoe UI", 11), rowheight=30)
        style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"))
        style.configure("TNotebook.Tab", font=("Segoe UI", 11), padding=(12, 6))
        style.configure("TCombobox", font=("Segoe UI", 11))
        style.configure("TButton", font=("Segoe UI", 11))
        style.configure("TLabel", font=("Segoe UI", 11))

        self.option_add("*TCombobox*Listbox.font", ("Segoe UI", 11))