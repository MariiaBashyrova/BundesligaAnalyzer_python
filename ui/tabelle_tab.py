import tkinter as tk
from tkinter import ttk
from concurrent.futures import ThreadPoolExecutor

from models.wettbewerb import Wettbewerb
from models.mannschaft import Mannschaft
from models.spiel import Spiel
from services.prognose_service import PrognoseService


class TabelleTab(ttk.Frame):

    def __init__(self, parent, executor: ThreadPoolExecutor):
        super().__init__(parent)

        self.executor = executor
        self.service = PrognoseService()

        self.wettbewerb: Wettbewerb | None = None
        self.mannschaften: list[Mannschaft] = []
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
            "platz": ("Pl.", 40),
            "mannschaft": ("Mannschaft", 210),
            "spiele": ("Sp.", 40),
            "siege": ("S", 35),
            "unentschieden": ("U", 35),
            "niederlagen": ("N", 35),
            "tore": ("Tore", 65),
            "tordifferenz": ("TD", 45),
            "punkte": ("Pkt.", 50),
            "min": ("Min. Pkt.", 65),
            "max": ("Max. Pkt.", 65),
            "plaetze": ("Platzbereich", 90),
            "prognose": ("Prognoseplatz", 100),
            "wahrscheinlichkeit": ("Wahrsch.", 75),
            "abweichung": ("Abw.", 50)
        }

        self.tree = ttk.Treeview(frame, columns=list(spalten), show="headings")
        self.tree.tag_configure("richtig", background="#D9EAD3", foreground="#205522")

        for key, (titel, breite) in spalten.items():
            self.tree.heading(key, text=titel)
            self.tree.column(key, width=breite, minwidth=breite,
                             anchor="w" if key == "mannschaft" else "center",
                             stretch=key == "mannschaft")

        scrollbar_y = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        scrollbar_x = ttk.Scrollbar(frame, orient="horizontal", command=self.tree.xview)

        self.tree.configure(yscrollcommand=scrollbar_y.set,
                            xscrollcommand=scrollbar_x.set)

        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar_y.grid(row=0, column=1, sticky="ns")
        scrollbar_x.grid(row=1, column=0, sticky="ew")

    def daten_setzen(self, wettbewerb: Wettbewerb | None,
                     mannschaften: list[Mannschaft], spiele: list[Spiel]):

        self.wettbewerb = wettbewerb
        self.mannschaften = mannschaften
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

        if self.wettbewerb is None or not self.spieltag_combo.get():
            self.info.set("")
            return

        spieltag = int(self.spieltag_combo.get())

        offene_spiele = sum(
            s.spieltag <= spieltag and not s.abgeschlossen
            for s in self.spiele
        )

        self.info.set("Tabelle wird berechnet ...")
        berechnen = (self.service.rueckblick_berechnen
             if offene_spiele == 0 else self.service.berechnen)
        future = self.executor.submit(
            berechnen, self.wettbewerb,
            spieltag, self.mannschaften, self.spiele
            )

        self._berechnung_pruefen(future, self.berechnung_id, offene_spiele)

    def _berechnung_pruefen(self, future, berechnung_id: int, offene_spiele: int):
        if berechnung_id != self.berechnung_id:
            future.cancel()
            return

        if not future.done():
            self.after(100, self._berechnung_pruefen,
                       future, berechnung_id, offene_spiele)
            return

        try:
            tabelle = future.result()

            for e in tabelle.eintraege:
                min_punkte = e.min_punkte if offene_spiele else ""
                max_punkte = e.max_punkte if offene_spiele else ""

                plaetze = ""
                if offene_spiele:
                    plaetze = (str(e.bester_platz)
                               if e.bester_platz == e.schlechtester_platz
                               else f"{e.bester_platz}-{e.schlechtester_platz}")

                prognose = e.prognostizierter_platz if e.prognostizierter_platz is not None else ""

                wahrscheinlichkeit = (f"{e.prognosewahrscheinlichkeit:.1%}"
                                      if e.prognosewahrscheinlichkeit is not None else "")
                tags = ("richtig",) if offene_spiele == 0 and self._prognose_richtig(e, tabelle.eintraege) else ()

                abweichung = ""

                if offene_spiele == 0 and e.prognostizierter_platz is not None:
                    abweichung = min(
                        abs(a.platz - e.prognostizierter_platz)
                        for a in tabelle.eintraege
                        if a.punkte == e.punkte
                        and a.tordifferenz == e.tordifferenz
                        and a.tore == e.tore
                    )
                self.tree.insert("", "end", tags=tags, values=(
                    e.platz,
                    e.mannschaft.name,
                    e.anzahl_spiele,
                    e.siege,
                    e.unentschieden,
                    e.niederlagen,
                    f"{e.tore}:{e.gegentore}",
                    e.tordifferenz,
                    e.punkte,
                    min_punkte,
                    max_punkte,
                    plaetze,
                    prognose,
                    wahrscheinlichkeit, abweichung
                ))

            if offene_spiele == 0:
                prognostiziert = [e for e in tabelle.eintraege if e.prognostizierter_platz is not None]
                richtig = sum(self._prognose_richtig(e, tabelle.eintraege) for e in prognostiziert)

                if prognostiziert:
                    self.info.set(f"Richtige Platzprognosen: {richtig}/{len(prognostiziert)} ({richtig / len(prognostiziert):.1%})")
                else:
                    self.info.set("Spieltag abgeschlossen | Keine statistische Prognose")
            elif offene_spiele <= self.service.MAX_SIMULATIONSSPIELE:
                self.info.set(f"{offene_spiele} offene Spiele | Simulationsprognose")
            else:
                self.info.set(f"{offene_spiele} offene Spiele | Bereichsprognose")

        except Exception as ex:
            self.info.set(f"Fehler: {ex}")

    @staticmethod
    def _prognose_richtig(e, eintraege) -> bool:
        if e.prognostizierter_platz is None:
            return False

        gleiche_plaetze = [
            a.platz for a in eintraege
            if a.punkte == e.punkte
            and a.tordifferenz == e.tordifferenz
            and a.tore == e.tore
        ]

        return e.prognostizierter_platz in gleiche_plaetze