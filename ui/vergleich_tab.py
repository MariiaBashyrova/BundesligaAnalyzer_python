import tkinter as tk
from tkinter import ttk

from models.wettbewerb import Wettbewerb
from models.mannschaft import Mannschaft
from models.spiel import Spiel
from services.tabellen_service import TabellenService
from services.vergleich_service import VergleichService


class VergleichTab(ttk.Frame):

    def __init__(self, parent):
        super().__init__(parent)

        self.tabellen_service = TabellenService()
        self.vergleich_service = VergleichService()

        self.wettbewerb: Wettbewerb | None = None
        self.mannschaften: list[Mannschaft] = []
        self.spiele: list[Spiel] = []

        self._auswahlleiste_erstellen()
        self._tabelle_erstellen()

    def _auswahlleiste_erstellen(self):
        frame = ttk.Frame(self, padding=10)
        frame.pack(fill="x")

        ttk.Label(frame, text="Spieltag 1:").pack(side="left")

        self.spieltag1_combo = ttk.Combobox(frame, state="readonly", width=8)
        self.spieltag1_combo.pack(side="left", padx=(5, 20))
        

        ttk.Label(frame, text="Spieltag 2:").pack(side="left")

        self.spieltag2_combo = ttk.Combobox(frame, state="readonly", width=8)
        self.spieltag2_combo.pack(side="left", padx=5)
        
        self.spieltag1_combo.bind("<<ComboboxSelected>>", self._spieltag1_gewechselt)
        self.spieltag2_combo.bind("<<ComboboxSelected>>", self._spieltag2_gewechselt)
        
        self.info = tk.StringVar()
        ttk.Label(frame, textvariable=self.info).pack(side="right")

    def _tabelle_erstellen(self):
        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        spalten = {
            "mannschaft": ("Mannschaft", 230),
            "platz_alt": ("Platz 1", 80),
            "platz_neu": ("Platz 2", 80),
            "platzveraenderung": ("Δ Platz", 80),
            "punkte_alt": ("Punkte 1", 80),
            "punkte_neu": ("Punkte 2", 80),
            "punkteveraenderung": ("Δ Punkte", 80)
        }

        self.tree = ttk.Treeview(frame, columns=list(spalten), show="headings")

        for key, (titel, breite) in spalten.items():
            self.tree.heading(key, text=titel)
            self.tree.column(key, width=breite,
                             anchor="w" if key == "mannschaft" else "center",
                             stretch=key == "mannschaft")

        self.tree.tag_configure("verbessert", background="#D9EAD3", foreground="#205522")
        self.tree.tag_configure("verschlechtert", background="#F4CCCC", foreground="#8B2020")

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)

    def daten_setzen(self, wettbewerb: Wettbewerb | None,
                     mannschaften: list[Mannschaft], spiele: list[Spiel]):

        self.wettbewerb = wettbewerb
        self.mannschaften = mannschaften
        self.spiele = spiele

        spieltage = sorted({s.spieltag for s in spiele if s.abgeschlossen})

        self.spieltag1_combo["values"] = spieltage
        self.spieltag2_combo["values"] = spieltage

        if spieltage:
            self.spieltag1_combo.set(spieltage[-2] if len(spieltage) > 1 else spieltage[-1])
            self.spieltag2_combo.set(spieltage[-1])
        else:
            self.spieltag1_combo.set("")
            self.spieltag2_combo.set("")

        self._vergleich_anzeigen()

    def _vergleich_anzeigen(self, event=None):
        self.tree.delete(*self.tree.get_children())
        self.info.set("")

        if self.wettbewerb is None or not self.spieltag1_combo.get() or not self.spieltag2_combo.get():
            return

        spieltag1 = int(self.spieltag1_combo.get())
        spieltag2 = int(self.spieltag2_combo.get())

        try:
            tabelle1 = self.tabellen_service.berechnen(
                self.wettbewerb, spieltag1, self.mannschaften, self.spiele)

            tabelle2 = self.tabellen_service.berechnen(
                self.wettbewerb, spieltag2, self.mannschaften, self.spiele)

            vergleich = self.vergleich_service.vergleichen(tabelle1, tabelle2)

            for e in vergleich:
                tags = ()

                if e.platzveraenderung > 0:
                    tags = ("verbessert",)
                elif e.platzveraenderung < 0:
                    tags = ("verschlechtert",)

                self.tree.insert("", "end", tags=tags, values=(
                    e.mannschaft.name,
                    e.platz_alt,
                    e.platz_neu,
                    f"{e.platzveraenderung:+d}" if e.platzveraenderung else "0",
                    e.punkte_alt,
                    e.punkte_neu,
                    f"{e.punkteveraenderung:+d}" if e.punkteveraenderung else "0"
                ))

            self.info.set(f"Vergleich: Spieltag {spieltag1} → {spieltag2}")

        except Exception as ex:
            self.info.set(f"Fehler: {ex}")

    def _spieltag1_gewechselt(self, event=None):
        if int(self.spieltag1_combo.get()) > int(self.spieltag2_combo.get()):
            self.spieltag2_combo.set(self.spieltag1_combo.get())

        self._vergleich_anzeigen()


    def _spieltag2_gewechselt(self, event=None):
        if int(self.spieltag2_combo.get()) < int(self.spieltag1_combo.get()):
            self.spieltag1_combo.set(self.spieltag2_combo.get())

        self._vergleich_anzeigen()        