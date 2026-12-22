import tkinter as tk
from tkinter import ttk
from models.spiel import Spiel


class SpieleTab(ttk.Frame):

    def __init__(self, parent):
        super().__init__(parent)

        self.spiele: list[Spiel] = []

        self._auswahlleiste_erstellen()
        self._tabelle_erstellen()

    def _auswahlleiste_erstellen(self):
        frame = ttk.Frame(self, padding=10)
        frame.pack(fill="x")

        ttk.Label(frame, text="Spieltag:").pack(side="left")

        self.spieltag_combo = ttk.Combobox(frame, state="readonly", width=8)
        self.spieltag_combo.pack(side="left", padx=5)
        self.spieltag_combo.bind("<<ComboboxSelected>>", self._spieltag_gewechselt)

        self.info = tk.StringVar()
        ttk.Label(frame, textvariable=self.info).pack(side="right")

    def _tabelle_erstellen(self):
        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        spalten = {
            "datum": ("Datum", 100),
            "uhrzeit": ("Uhrzeit", 70),
            "heim": ("Heimmannschaft", 220),
            "gast": ("Gastmannschaft", 220),
            "ergebnis": ("Ergebnis", 90),
            "status": ("Status", 110)
        }

        self.tree = ttk.Treeview(frame, columns=list(spalten), show="headings")

        for key, (titel, breite) in spalten.items():
            self.tree.heading(key, text=titel)
            self.tree.column(key, width=breite, anchor="center",
                             stretch=key in ("heim", "gast"))

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)

    def daten_setzen(self, spiele: list[Spiel]):
        self.spiele = spiele

        spieltage = sorted({s.spieltag for s in spiele})
        self.spieltag_combo["values"] = spieltage

        if spieltage:
            offene_spieltage = [s.spieltag for s in spiele if not s.abgeschlossen]
            spieltag = min(offene_spieltage) if offene_spieltage else max(spieltage)
            self.spieltag_combo.set(spieltag)
        else:
            self.spieltag_combo.set("")

        self._spieltag_gewechselt()

    def _spieltag_gewechselt(self, event=None):
        self.tree.delete(*self.tree.get_children())

        if not self.spieltag_combo.get():
            self.info.set("")
            return

        spieltag = int(self.spieltag_combo.get())
        spiele = sorted(
            [s for s in self.spiele if s.spieltag == spieltag],
            key=lambda s: s.spielbeginn
        )

        for spiel in spiele:
            ergebnis = f"{spiel.heimtore} : {spiel.gasttore}" if spiel.abgeschlossen else "-"
            status = "Beendet" if spiel.abgeschlossen else "Offen"

            self.tree.insert("", "end", values=(
                spiel.spielbeginn.strftime("%d.%m.%Y"),
                spiel.spielbeginn.strftime("%H:%M"),
                spiel.heimmannschaft.name,
                spiel.gastmannschaft.name,
                ergebnis,
                status
            ))

        abgeschlossen = sum(s.abgeschlossen for s in spiele)
        self.info.set(f"{abgeschlossen} von {len(spiele)} Spielen abgeschlossen")