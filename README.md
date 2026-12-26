# Bundesliga Analyzer 2.0

Eine Desktop-Anwendung zur Analyse der deutschen Fußballligen und zur Berechnung von Spiel- und Tabellenprognosen. Das Projekt entstand als Abschlussprojekt im Python-Kurs der Umschulung zur Fachinformatikerin für Anwendungsentwicklung.

Die Anwendung lädt Spieldaten aus OpenLigaDB, speichert sie lokal in einer SQLite-Datenbank und berechnet Tabellen sowie Prognosen anhand der verfügbaren Ergebnisse.

## Funktionen

- Auswahl der 1. Bundesliga, 2. Bundesliga oder 3. Liga und einer Saison.
- **Spiele:** Spielplan, Ergebnisse, Spielstatus, bisherige Tabellenplätze der Mannschaften und Wahrscheinlichkeiten für Heimsieg (1), Unentschieden (X) und Auswärtssieg (2).
- **Tabelle & Prognose:** aktuelle bzw. historische Tabelle, minimal und maximal erreichbare Punkte, mögliche Tabellenplätze und statistische Platzprognose.
- **Vergleich:** Gegenüberstellung von zwei Spieltagen mit Veränderungen der Platzierung und Punktzahl.
- Rückblickende Auswertung von Prognosen für bereits gespielte Spieltage.
- Lokale Datenspeicherung und manuelle Aktualisierung über OpenLigaDB.

<!-- Sobald die aktuellen Bilder im Repository liegen, die öffnende und schließende Kommentarzeile entfernen.

## Screenshots

### Spiele
![Spiele und Ergebnisprognosen](assets/screenshots/spiele.png)

### Tabelle & Prognose
![Tabelle und Platzprognosen](assets/screenshots/tabelle.png)

### Vergleich
![Vergleich zweier Spieltage](assets/screenshots/vergleich.png)

-->

## Verwendete Technologien

| Technologie | Einsatz |
| --- | --- |
| Python 3.14 | Programmiersprache |
| Tkinter / ttk | Grafische Benutzeroberfläche |
| SQLite / sqlite3 | Lokale relationale Datenbank |
| requests | HTTP-Anfragen an die OpenLigaDB-API |
| concurrent.futures | Hintergrundverarbeitung |
| unittest | Automatisierte Tests |
| Git / GitHub | Versionsverwaltung |

## Installation und Programmstart

Voraussetzungen: Python 3.14 mit Tkinter, Git (zum Klonen des Repositorys) und Internetzugang für den erstmaligen Datenimport bzw. die Aktualisierung.

Das Repository klonen oder als ZIP herunterladen und entpacken. Anschließend PowerShell im Projektverzeichnis öffnen.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Alternativ ist der Start ohne Aktivierung der virtuellen Umgebung möglich:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Die lokale Datenbank wird beim Programmstart initialisiert. Die benötigten Wettbewerbsdaten werden bei Bedarf geladen. Bereits gespeicherte Daten können ohne erneuten Import verwendet werden.

## Bedienung

1. Liga und Saison auswählen.
2. In einem der drei Register den gewünschten Spieltag bzw. die beiden Vergleichsspieltage auswählen.
3. Über **Aktualisieren** neue Daten von OpenLigaDB abrufen.

## Prognoseverfahren

Die Anwendung unterscheidet zwei Arten von Prognosen:

- **Mathematische Prognose:** Berechnung erreichbarer Punkte und Tabellenplätze anhand noch offener Spiele. Bei maximal zehn offenen Spielen werden alle möglichen Kombinationen aus Sieg, Unentschieden und Niederlage untersucht; bei mehr Spielen wird eine vereinfachte Bereichsprognose verwendet.
- **Statistische Prognose:** Berechnung von Ergebniswahrscheinlichkeiten mit einer Poisson-Verteilung auf Grundlage der bisherigen Heim- und Auswärtstorstatistik. Aus den wahrscheinlichsten Spielergebnissen wird eine gemeinsame Prognosetabelle gebildet.

Die statistische Prognose steht frühestens ab dem 11. Spieltag und nur bei ausreichender Datenbasis zur Verfügung. Sie liefert keine Garantie für das tatsächliche Ergebnis.

Weitere erprobte Modelle (Tabellenplatzdifferenz, direkte Begegnungen und kombinierte Modelle) sind zu Forschungs- und Vergleichszwecken im Projekt erhalten. In der produktiven Anwendung wird in allen drei Ligen die Torstatistik verwendet.

## Projektstruktur

```text
BundesligaAnalyzer_python/
├── main.py                # Programmeinstieg
├── models/                # Datenmodelle
├── services/              # Datenzugriff, Berechnungen und Prognosen
├── ui/                    # Tkinter-Oberfläche
├── tests/                 # Unit-Tests
├── experimente/           # Backtesting und Modellvergleiche
├── assets/                # Programmsymbol
├── requirements.txt       # Python-Abhängigkeiten
├── .gitignore
├── README.md
└── Dokumentation.md
```

## Tests

```powershell
python -m unittest discover -s tests -v
```

Beim abschließenden Testdurchlauf auf dem Entwicklungsrechner wurden 63 Unit-Tests erfolgreich ausgeführt. Zusätzlich wurden 27 manuelle Funktions- und Fehlerfallprüfungen erfolgreich durchgeführt.

## Datenquelle und Einschränkungen

Die Spiel- und Mannschaftsdaten stammen aus [OpenLigaDB](https://www.openligadb.de/). Die Datenqualität hängt von der Vollständigkeit und Korrektheit der bereitgestellten Informationen ab. Die statistischen Prognosen berücksichtigen keine Verletzungen, Aufstellungen, Motivation oder kurzfristige Ereignisse. Die Tabellenberechnung verwendet vereinfachte Kriterien zur Auflösung von Gleichständen.

Eine ausführliche Beschreibung der Architektur, Algorithmen, Modellvergleiche und Tests befindet sich in der [Projektdokumentation](Dokumentation.md).

## Autorin

Mariia Bashyrova
