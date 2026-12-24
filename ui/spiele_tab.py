import tkinter as tk
from tkinter import ttk
from models.spiel import Spiel
from services.spielprognose_service import SpielprognoseService
from datetime import datetime
from services.tabellen_service import TabellenService

class SpieleTab(ttk.Frame):

    def __init__(self, parent, executor):
        super().__init__(parent)

        self.executor = executor
        self.prognose_service = SpielprognoseService()
        self.tabellen_service = TabellenService()
        self.spiele: list[Spiel] = []
        self.berechnung_id = 0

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
            "datum": ("Datum", 95),
            "uhrzeit": ("Uhrzeit", 60),
            "heim": ("Heimmannschaft", 180),
            "gast": ("Gastmannschaft", 180),
            "ergebnis": ("Ergebnis", 75),
            "status": ("Status", 75),
            "platzdiff": ("Platzdiff.", 85),
            "heimsieg": ("1", 65),
            "unentschieden": ("X", 65),
            "auswaertssieg": ("2", 65),
            "prognose": ("Prognose", 85)
        }

        self.tree = ttk.Treeview(frame, columns=list(spalten), show="headings")

        for key, (titel, breite) in spalten.items():
            self.tree.heading(key, text=titel)
            self.tree.column(key, width=breite, anchor="w" if key in ("heim", "gast") else "center",
                             stretch=key in ("heim", "gast"))

        self.tree.tag_configure("richtig", background="#D9EAD3", foreground="#205522")
        self.tree.tag_configure("falsch", background="#F4CCCC", foreground="#8B2020")

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        scrollbar_x = ttk.Scrollbar(frame, orient="horizontal", command=self.tree.xview)

        self.tree.configure(yscrollcommand=scrollbar.set,
                            xscrollcommand=scrollbar_x.set)

        scrollbar_x.pack(side="bottom", fill="x")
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
        self.berechnung_id += 1
        self.tree.delete(*self.tree.get_children())

        if not self.spieltag_combo.get():
            self.info.set("")
            return

        spieltag = int(self.spieltag_combo.get())

        spiele = sorted(
            [s for s in self.spiele if s.spieltag == spieltag],
            key=lambda s: s.spielbeginn
        )

        self._spiele_anzeigen(spiele, {})

        if spieltag < self.prognose_service.MIN_SPIELTAG:
            self.info.set("Noch nicht genügend Statistikdaten")
            return

        self.info.set("Prognosen werden berechnet ...")

        future = self.executor.submit(
            self.prognose_service.berechnen, spieltag, self.spiele
        )

        self._prognosen_pruefen(future, spiele, self.berechnung_id)

    def _prognosen_pruefen(self, future, spiele, berechnung_id):
        if berechnung_id != self.berechnung_id:
            return

        if not future.done():
            self.after(100, self._prognosen_pruefen,
                       future, spiele, berechnung_id)
            return

        try:
            prognosen = future.result()
            self._spiele_anzeigen(spiele, prognosen)

        except Exception as ex:
            self.info.set(f"Prognosefehler: {ex}")

    def _ergebnis_ermitteln(self, spiel):
        if spiel.heimtore > spiel.gasttore:
            return "1"
        if spiel.heimtore == spiel.gasttore:
            return "X"
        return "2"

    def _spiele_anzeigen(self, spiele, prognosen):
        self.tree.delete(*self.tree.get_children())

        richtig = 0
        anzahl_prognosen = 0
        ergebnisnamen = ("1", "X", "2")

        tabellenplaetze = self._tabellenplaetze_ermitteln(spiele)

        for spiel in spiele:
            ergebnis = f"{spiel.heimtore} : {spiel.gasttore}" if spiel.abgeschlossen else "-"
            status = "Beendet" if spiel.abgeschlossen else "Offen"

            heimname = spiel.heimmannschaft.name
            gastname = spiel.gastmannschaft.name

            heim_platz = tabellenplaetze.get(spiel.heimmannschaft.id)
            gast_platz = tabellenplaetze.get(spiel.gastmannschaft.id)

            platzdiff = ""

            if heim_platz is not None and gast_platz is not None:
                heimname += f" ({heim_platz})"
                gastname += f" ({gast_platz})"
                platzdiff = f"{gast_platz - heim_platz:+d}"

            wahrscheinlichkeiten = prognosen.get(spiel.id)

            p1, px, p2 = "", "", ""
            prognose = ""
            tags = ()

            if wahrscheinlichkeiten is not None:
                p1, px, p2 = [f"{p:.1%}" for p in wahrscheinlichkeiten]

                maximum = max(wahrscheinlichkeiten)

                prognose_indizes = [
                    i for i, p in enumerate(wahrscheinlichkeiten)
                    if abs(p - maximum) < 1e-12
                ]

                prognose = "/".join(ergebnisnamen[i] for i in prognose_indizes)

                if spiel.abgeschlossen:
                    anzahl_prognosen += 1
                    ist_ergebnis = self._ergebnis_ermitteln(spiel)

                    if ist_ergebnis in prognose.split("/"):
                        richtig += 1 / len(prognose_indizes)
                        tags = ("richtig",)
                    else:
                        tags = ("falsch",)

            self.tree.insert("", "end", values=(
                spiel.spielbeginn.strftime("%d.%m.%Y"),
                spiel.spielbeginn.strftime("%H:%M"),
                heimname,
                gastname,
                ergebnis,
                status,
                platzdiff,
                p1, px, p2,
                prognose
            ), tags=tags)

        abgeschlossen = sum(s.abgeschlossen for s in spiele)

        info = f"{abgeschlossen} von {len(spiele)} Spielen abgeschlossen"

        if anzahl_prognosen:
            info += f" | Trefferquote: {richtig / anzahl_prognosen:.1%}"
        elif not prognosen:
            info += " | Keine Prognosen verfügbar"

        self.info.set(info)

    def _tabellenplaetze_ermitteln(self, spiele):
        if not spiele:
            return {}

        wettbewerb = spiele[0].wettbewerb
        spieltag = spiele[0].spieltag
        stichtag = min(datetime.now(), min(s.spielbeginn for s in spiele))

        mannschaften = {}

        for spiel in self.spiele:
            mannschaften[spiel.heimmannschaft.id] = spiel.heimmannschaft
            mannschaften[spiel.gastmannschaft.id] = spiel.gastmannschaft

        vergangene_spiele = [
            s for s in self.spiele
            if s.abgeschlossen and s.spielbeginn < stichtag
        ]

        if not vergangene_spiele:
            return {}

        tabelle = self.tabellen_service.berechnen(
            wettbewerb,
            max(s.spieltag for s in vergangene_spiele),
            list(mannschaften.values()),
            vergangene_spiele
        )

        return {e.mannschaft.id: e.platz for e in tabelle.eintraege}    