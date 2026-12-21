import sqlite3
from pathlib import Path
from models.liga import Liga
from models.saison import Saison
from models.wettbewerb import Wettbewerb
from models.mannschaft import Mannschaft
from models.spiel import Spiel
from datetime import datetime


class DatenbankService:

    def __init__(self, db_pfad: str = "data/bundesliga.db"):
        self._db_pfad = Path(db_pfad)
        self._db_pfad.parent.mkdir(parents=True, exist_ok=True)
        self.initialisieren()

    def _verbindung_erstellen(self) -> sqlite3.Connection:
        verbindung = sqlite3.connect(self._db_pfad)
        verbindung.row_factory = sqlite3.Row
        verbindung.execute("PRAGMA foreign_keys = ON")
        return verbindung

    def initialisieren(self) -> None:
        verbindung = self._verbindung_erstellen()

        try:
            verbindung.executescript("""
                CREATE TABLE IF NOT EXISTS ligen (
                    id INTEGER PRIMARY KEY,
                    kuerzel TEXT NOT NULL UNIQUE,
                    name TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS saisons (
                    jahr INTEGER PRIMARY KEY
                );

                CREATE TABLE IF NOT EXISTS wettbewerbe (
                    id INTEGER PRIMARY KEY,
                    liga_id INTEGER NOT NULL,
                    saison_jahr INTEGER NOT NULL,
                    FOREIGN KEY (liga_id) REFERENCES ligen(id),
                    FOREIGN KEY (saison_jahr) REFERENCES saisons(jahr),
                    UNIQUE (liga_id, saison_jahr)
                );

                CREATE TABLE IF NOT EXISTS mannschaften (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    kurzname TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS wettbewerb_mannschaften (
                    wettbewerb_id INTEGER NOT NULL,
                    mannschaft_id INTEGER NOT NULL,
                    PRIMARY KEY (wettbewerb_id, mannschaft_id),
                    FOREIGN KEY (wettbewerb_id) REFERENCES wettbewerbe(id),
                    FOREIGN KEY (mannschaft_id) REFERENCES mannschaften(id)
                );

                CREATE TABLE IF NOT EXISTS spiele (
                    id INTEGER PRIMARY KEY,
                    wettbewerb_id INTEGER NOT NULL,
                    heimmannschaft_id INTEGER NOT NULL,
                    gastmannschaft_id INTEGER NOT NULL,
                    spieltag INTEGER NOT NULL,
                    spielbeginn TEXT NOT NULL,
                    heimtore INTEGER,
                    gasttore INTEGER,
                    abgeschlossen INTEGER NOT NULL DEFAULT 0,
                    FOREIGN KEY (wettbewerb_id) REFERENCES wettbewerbe(id),
                    FOREIGN KEY (heimmannschaft_id) REFERENCES mannschaften(id),
                    FOREIGN KEY (gastmannschaft_id) REFERENCES mannschaften(id),
                    CHECK (abgeschlossen IN (0, 1))
                );
            """)

            verbindung.commit()

        finally:
            verbindung.close()

    def _ausfuehren(self, sql: str, parameter: tuple = (),
                verbindung: sqlite3.Connection | None = None) -> None:

        if verbindung is not None:
            verbindung.execute(sql, parameter)
            return

        verbindung = self._verbindung_erstellen()
        try:
            verbindung.execute(sql, parameter)
            verbindung.commit()
        finally:
            verbindung.close()

    def liga_speichern(self, liga: Liga, verbindung=None) -> None:
        self._ausfuehren("""
            INSERT INTO ligen (id, kuerzel, name)
            VALUES (?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                kuerzel = excluded.kuerzel,
                name = excluded.name
        """, (liga.id, liga.kuerzel, liga.name), verbindung=verbindung)

    def saison_speichern(self, saison: Saison, verbindung=None) -> None:
        self._ausfuehren("""
            INSERT INTO saisons (jahr)
            VALUES (?)
            ON CONFLICT(jahr) DO NOTHING
        """, (saison.jahr,), verbindung=verbindung)

    def wettbewerb_speichern(self, wettbewerb: Wettbewerb, verbindung=None) -> None:
        self._ausfuehren("""
            INSERT INTO wettbewerbe (id, liga_id, saison_jahr)
            VALUES (?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                liga_id = excluded.liga_id,
                saison_jahr = excluded.saison_jahr
        """, (wettbewerb.id, wettbewerb.liga.id, wettbewerb.saison.jahr), verbindung=verbindung)

    def mannschaft_speichern(self, mannschaft: Mannschaft, verbindung=None) -> None:
        self._ausfuehren("""
            INSERT INTO mannschaften (id, name, kurzname)
            VALUES (?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                name = excluded.name,
                kurzname = excluded.kurzname
        """, (mannschaft.id, mannschaft.name, mannschaft.kurzname), verbindung=verbindung)

    def wettbewerb_mannschaft_speichern(self, wettbewerb: Wettbewerb, mannschaft: Mannschaft, verbindung=None) -> None:
        self._ausfuehren("""
            INSERT INTO wettbewerb_mannschaften (wettbewerb_id, mannschaft_id)
            VALUES (?, ?)
            ON CONFLICT(wettbewerb_id, mannschaft_id) DO NOTHING
        """, (wettbewerb.id, mannschaft.id), verbindung=verbindung)


    def spiel_speichern(self, spiel: Spiel, verbindung=None) -> None:
        self._ausfuehren("""
            INSERT INTO spiele (id, wettbewerb_id, heimmannschaft_id, 
                gastmannschaft_id, spieltag, spielbeginn, heimtore, gasttore, abgeschlossen)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                wettbewerb_id = excluded.wettbewerb_id,
                heimmannschaft_id = excluded.heimmannschaft_id,
                gastmannschaft_id = excluded.gastmannschaft_id,
                spieltag = excluded.spieltag,
                spielbeginn = excluded.spielbeginn,
                heimtore = excluded.heimtore,
                gasttore = excluded.gasttore,
                abgeschlossen = excluded.abgeschlossen
        """, (spiel.id, spiel.wettbewerb.id, 
              spiel.heimmannschaft.id, spiel.gastmannschaft.id, 
              spiel.spieltag, spiel.spielbeginn.isoformat(), 
              spiel.heimtore, spiel.gasttore, int(spiel.abgeschlossen)), verbindung=verbindung)    

    def _abfragen(self, sql: str, parameter: tuple = ()) -> list[sqlite3.Row]:
        verbindung = self._verbindung_erstellen()
        try:
            return verbindung.execute(sql, parameter).fetchall()
        finally:
            verbindung.close()    

    def ligen_laden(self) -> list[Liga]:
        zeilen = self._abfragen("SELECT * FROM ligen ORDER BY kuerzel")
        return [Liga(z["id"], z["kuerzel"], z["name"]) for z in zeilen]  

    def saisons_laden(self) -> list[Saison]:
        zeilen = self._abfragen("SELECT * FROM saisons ORDER BY jahr DESC")
        return [Saison(z["jahr"]) for z in zeilen]   

    def wettbewerbe_laden(self, liga_id: int | None = None) -> list[Wettbewerb]:
        sql = """
            SELECT w.id, w.saison_jahr, l.id AS liga_id, l.kuerzel, l.name
            FROM wettbewerbe w
            JOIN ligen l ON w.liga_id = l.id
        """
        parameter = ()

        if liga_id is not None:
            sql += " WHERE w.liga_id = ?"
            parameter = (liga_id,)

        sql += " ORDER BY w.saison_jahr DESC, l.kuerzel"

        return [
            Wettbewerb(z["id"], Liga(z["liga_id"], z["kuerzel"], z["name"]), Saison(z["saison_jahr"]))
            for z in self._abfragen(sql, parameter)
        ]
    
    def wettbewerb_laden(self, liga: Liga, saison: Saison) -> Wettbewerb | None:
        zeilen = self._abfragen("""
            SELECT id FROM wettbewerbe
            WHERE liga_id = ? AND saison_jahr = ?
        """, (liga.id, saison.jahr))

        return Wettbewerb(zeilen[0]["id"], liga, saison) if zeilen else None

    def mannschaften_laden(self, wettbewerb: Wettbewerb) -> list[Mannschaft]:
        zeilen = self._abfragen("""
            SELECT m.*
            FROM mannschaften m
            JOIN wettbewerb_mannschaften wm ON m.id = wm.mannschaft_id
            WHERE wm.wettbewerb_id = ?
            ORDER BY m.name
        """, (wettbewerb.id,))

        return [Mannschaft(z["id"], z["name"], z["kurzname"]) for z in zeilen]

    def spiele_laden(self, wettbewerb: Wettbewerb, spieltag: int | None = None) -> list[Spiel]:
        mannschaften = {m.id: m for m in self.mannschaften_laden(wettbewerb)}

        sql = "SELECT * FROM spiele WHERE wettbewerb_id = ?"
        parameter = (wettbewerb.id,)

        if spieltag is not None:
            sql += " AND spieltag = ?"
            parameter += (spieltag,)

        sql += " ORDER BY spieltag, spielbeginn"

        return [
            Spiel(
                z["id"], wettbewerb,
                mannschaften[z["heimmannschaft_id"]],
                mannschaften[z["gastmannschaft_id"]],
                z["spieltag"], datetime.fromisoformat(z["spielbeginn"]),
                z["heimtore"], z["gasttore"], bool(z["abgeschlossen"])
            )
            for z in self._abfragen(sql, parameter)
        ]

    def spieltage_laden(self, wettbewerb: Wettbewerb) -> list[int]:
        zeilen = self._abfragen("""
            SELECT DISTINCT spieltag
            FROM spiele
            WHERE wettbewerb_id = ?
            ORDER BY spieltag
        """, (wettbewerb.id,))

        return [z["spieltag"] for z in zeilen]

    def wettbewerbsdaten_speichern(self, wettbewerb: Wettbewerb,
                               mannschaften: list[Mannschaft],
                               spiele: list[Spiel]) -> None:

        verbindung = self._verbindung_erstellen()

        try:
            verbindung.execute("BEGIN")

            self.liga_speichern(wettbewerb.liga, verbindung)
            self.saison_speichern(wettbewerb.saison, verbindung)
            self.wettbewerb_speichern(wettbewerb, verbindung)

            for mannschaft in mannschaften:
                self.mannschaft_speichern(mannschaft, verbindung)
                self.wettbewerb_mannschaft_speichern(wettbewerb, mannschaft, verbindung)

            for spiel in spiele:
                self.spiel_speichern(spiel, verbindung)

            verbindung.commit()

        except Exception:
            verbindung.rollback()
            raise

        finally:
            verbindung.close()

    def wettbewerbsdaten_vorhanden(self, wettbewerb: Wettbewerb) -> bool:
        zeilen = self._abfragen("""
            SELECT EXISTS (
                SELECT 1 FROM spiele WHERE wettbewerb_id = ?
            ) AS vorhanden
        """, (wettbewerb.id,))

        return bool(zeilen[0]["vorhanden"])        