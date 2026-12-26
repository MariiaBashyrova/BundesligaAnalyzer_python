# Projektdokumentation – Bundesliga Analyzer 2.0

**Autorin:** Mariia Bashyrova  
**Ausbildung:** Umschulung zur Fachinformatikerin für Anwendungsentwicklung  
**Projekt:** Abschlussprojekt im Python-Kurs  
**Stand:** Dezember 2026

## Inhaltsverzeichnis

1. [Projektbeschreibung und Zielsetzung](#1-projektbeschreibung-und-zielsetzung)
2. [Anforderungen und Projektumfang](#2-anforderungen-und-projektumfang)
3. [Technologien und Entwicklungsumgebung](#3-technologien-und-entwicklungsumgebung)
4. [Softwarearchitektur](#4-softwarearchitektur)
5. [Datenmodell und Datenbank](#5-datenmodell-und-datenbank)
6. [Fachliche Logik und Prognoseverfahren](#6-fachliche-logik-und-prognoseverfahren)
7. [Benutzeroberfläche und Programmablauf](#7-benutzeroberfläche-und-programmablauf)
8. [Modellvergleich und Backtesting](#8-modellvergleich-und-backtesting)
9. [Testkonzept und Testergebnisse](#9-testkonzept-und-testergebnisse)
10. [Installation und Ausführung](#10-installation-und-ausführung)
11. [Einschränkungen und mögliche Erweiterungen](#11-einschränkungen-und-mögliche-erweiterungen)
12. [Fazit](#12-fazit)

## 1. Projektbeschreibung und Zielsetzung

Bundesliga Analyzer 2.0 ist eine Desktop-Anwendung zur Analyse von Fußballspielen und Tabellenständen der drei höchsten deutschen Fußballligen. Die Anwendung ermöglicht nicht nur die Darstellung vorhandener Ergebnisse, sondern auch die Berechnung mathematisch erreichbarer Tabellenplätze und statistischer Prognosen.

Die Grundidee und ein Teil der fachlichen Funktionalität waren bereits in einer selbst entwickelten C#-Anwendung vorhanden. Für das Python-Abschlussprojekt wurde die Idee mit einer eigenständigen Python-Implementierung aufgegriffen und um statistische Analyseverfahren, Modellvergleiche und automatisierte Tests erweitert.

### Motivation

Eine gewöhnliche Fußballtabelle zeigt den aktuellen Stand. Sie beantwortet jedoch nicht unmittelbar, welche Tabellenpositionen eine Mannschaft nach dem nächsten Spieltag erreichen kann, wie wahrscheinlich die einzelnen Spielergebnisse sind oder wie sich die Platzierung zwischen zwei Spieltagen verändert hat.

Das Projekt verbindet deshalb die Berechnung von Tabellen mit einer mathematischen Szenarioanalyse und einer statistischen Auswertung.

### Projektziele

- Anwendung der im Python-Kurs erworbenen Kenntnisse in einem zusammenhängenden Projekt.
- Nutzung einer REST-API zur Beschaffung externer Daten.
- Modellierung fachlicher Entitäten und relationaler Beziehungen.
- Trennung von Benutzeroberfläche, Fachlogik und Datenzugriff.
- Entwicklung nachvollziehbarer Berechnungs- und Prognoseverfahren.
- Überprüfung der Ergebnisse durch Unit-Tests, manuelle Tests und Backtesting.

## 2. Anforderungen und Projektumfang

### 2.1 Funktionale Anforderungen

| Nr. | Anforderung |
| --- | --- |
| F01 | Auswahl der 1. Bundesliga, 2. Bundesliga oder 3. Liga sowie einer Saison. |
| F02 | Abruf von Wettbewerbs-, Mannschafts- und Spieldaten aus OpenLigaDB. |
| F03 | Speicherung und Aktualisierung der Daten in einer lokalen SQLite-Datenbank. |
| F04 | Anzeige der Spiele eines Spieltags mit Ergebnissen und Spielstatus. |
| F05 | Berechnung der Tabelle bis zu einem ausgewählten Spieltag. |
| F06 | Berechnung minimal und maximal erreichbarer Punkte und möglicher Tabellenpositionen. |
| F07 | Statistische Berechnung der Wahrscheinlichkeiten für Heimsieg, Unentschieden und Auswärtssieg. |
| F08 | Bildung einer gemeinsamen statistischen Prognosetabelle. |
| F09 | Rückblickende Berechnung von Prognosen und Vergleich mit tatsächlichen Ergebnissen. |
| F10 | Vergleich zweier Tabellenstände innerhalb derselben Saison. |
| F11 | Anzeige von Berechnungs- und Ladestatus sowie Fehlermeldungen. |

### 2.2 Nichtfunktionale Anforderungen

- **Wartbarkeit:** modularer Aufbau, fachlich benannte Klassen und Methoden, getrennte Verantwortlichkeiten.
- **Benutzerfreundlichkeit:** gemeinsame Auswahl von Liga und Saison, drei übersichtliche Register, verständliche Beschriftungen und farbliche Kennzeichnung von Abweichungen bzw. Übereinstimmungen.
- **Reaktionsfähigkeit:** zeitaufwendige Ladevorgänge und Prognosen werden im Hintergrund ausgeführt.
- **Datenintegrität:** eindeutige Schlüssel, Fremdschlüssel und transaktionale Speicherung von Wettbewerbsdaten.
- **Nachvollziehbarkeit:** dokumentierte Prognoseannahmen und reproduzierbare Rückrechnungen bei identischem Datenstand.

### 2.3 Abgrenzung

Nicht Teil der Anwendung sind Live-Tracking einzelner Spielereignisse, Verwaltung von Spielern und Aufstellungen, Benutzerkonten, Wettangebote oder eine Speicherung früherer Prognosestände. Prognosen werden bei Bedarf aus den verfügbaren Spieldaten neu berechnet. Die Experimente zur Modellverbesserung bleiben getrennt von der eigentlichen Anwendungsoberfläche.

## 3. Technologien und Entwicklungsumgebung

| Technologie | Verwendung / Begründung |
| --- | --- |
| Python 3.14 | Implementierung der gesamten Anwendung. |
| Tkinter und ttk | Standardbibliothek zur Erstellung der Desktop-Oberfläche. |
| SQLite und sqlite3 | Dateibasierte relationale Datenbank ohne separaten Datenbankserver. |
| requests | Durchführung der HTTP-Anfragen an OpenLigaDB und Verarbeitung der API-Antworten. |
| datetime | Verarbeitung von Spielterminen und zeitlichen Prognosestichtagen. |
| concurrent.futures | Ausführung aufwendiger Operationen außerhalb des GUI-Hauptthreads. |
| itertools / mathematische Standardbibliothek | Verarbeitung von Szenarien und statistische Berechnungen. |
| unittest | Automatisierte Überprüfung der Geschäftslogik. |
| Visual Studio Code / PowerShell | Entwicklung und Ausführung unter Windows. |
| Git und GitHub | Versionsverwaltung und Dokumentation der Entwicklungsschritte. |

Die externen Python-Abhängigkeiten sind in `requirements.txt` festgehalten. Die virtuelle Umgebung `.venv`, die lokale Datenbank und generierte Python-Cachedateien werden nicht in Git versioniert.

## 4. Softwarearchitektur

### 4.1 Schichtenmodell

Die Anwendung ist in Datenmodelle, Services, Benutzeroberfläche, Tests und Experimente aufgeteilt.

```mermaid
flowchart TD
    USER[Benutzerin / Benutzer] --> UI[Tkinter-Oberfläche – ui/]
    UI --> S[Service-Schicht – services/]
    S --> M[Datenmodelle – models/]
    S --> DB[DatenbankService]
    S --> API[OpenLigaDBService]
    DB --> SQL[(SQLite)]
    API --> WEB[OpenLigaDB-API]
    TEST[Unit-Tests – tests/] -. prüft .-> S
    EXP[Experimente – experimente/] -. nutzt .-> S
```

Die Datenmodelle bilden fachliche Objekte ab. Die eigentliche Berechnungslogik ist in den Services implementiert. Die Benutzeroberfläche ruft diese Services auf und stellt die Ergebnisse dar, ohne die fachlichen Berechnungsverfahren selbst zu implementieren.

### 4.2 Verantwortlichkeiten der wichtigsten Services

| Klasse | Aufgabe |
| --- | --- |
| `OpenLigaDBService` | Laden und Aufbereitung externer Liga-, Saison-, Mannschafts- und Spieldaten. |
| `DatenbankService` | Initialisierung der SQLite-Datenbank, Speicherung, Aktualisierung und Laden von Daten. |
| `TabellenService` | Berechnung der Tabelle aus abgeschlossenen Spielen. |
| `PrognoseService` | Mathematische und statistische Tabellenprognose sowie rückblickende Platzprognose. |
| `SpielwahrscheinlichkeitService` | Berechnung von Spielwahrscheinlichkeiten anhand der Torstatistik. |
| `SpielprognoseService` | Auswahl und Anwendung des Prognosemodells auf die Einzelspiele eines Spieltags. |
| `VergleichService` | Ermittlung von Platz- und Punktveränderungen zwischen zwei Tabellenständen. |

Ergänzende Services für Tabellenplatzwahrscheinlichkeiten, direkte Begegnungen und kombinierte Prognosemodelle dienen der Modelluntersuchung. Für die endgültige Anwendung sind die Gewichte so gewählt, dass ausschließlich die Torstatistik verwendet wird.

### 4.3 Hintergrundverarbeitung

Ein gemeinsamer `ThreadPoolExecutor` führt zeitaufwendige Datenlade- und Prognoseoperationen im Hintergrund aus. Tkinter prüft über `after()` regelmäßig, ob das Ergebnis vorliegt. Die Aktualisierung der Oberfläche erfolgt im GUI-Hauptthread.

Bei einem Wechsel des Spieltags werden veraltete Berechnungsergebnisse durch eine Berechnungs-ID erkannt und nicht mehr angezeigt. Dadurch wird vermieden, dass ein verspätetes Ergebnis die neu ausgewählte Ansicht überschreibt.

## 5. Datenmodell und Datenbank

### 5.1 Fachliche Modelle

| Modell | Bedeutung |
| --- | --- |
| `Liga` | Eine Fußballliga mit ID, Kürzel und Name. |
| `Saison` | Eine Saison, identifiziert durch ihr Startjahr. |
| `Wettbewerb` | Kombination aus Liga und Saison. |
| `Mannschaft` | Ein Verein bzw. eine teilnehmende Mannschaft. |
| `Spiel` | Begegnung innerhalb eines Wettbewerbs mit Heim- und Gastmannschaft, Spieltag, Termin, Toren und Abschlussstatus. |
| `Tabelle` | Berechneter Tabellenstand eines Wettbewerbs zu einem Spieltag. |
| `Tabelleneintrag` | Tabellenwerte einer einzelnen Mannschaft. |
| `Prognoseeintrag` | Erweiterung des Tabelleneintrags um Punkte- und Platzbereiche sowie statistische Prognosewerte. |
| `Vergleichseintrag` | Gegenüberstellung der Platzierungen und Punkte einer Mannschaft zu zwei Spieltagen. |

Der Wettbewerb stellt die Verbindung von Liga und Saison her. Die Mannschaften werden unabhängig von einzelnen Wettbewerben verwaltet, weil sie in verschiedenen Saisons und gegebenenfalls in unterschiedlichen Ligen antreten können.

Ein `Prognoseeintrag` erbt die Eigenschaften des `Tabelleneintrags` und ergänzt sie um prognosespezifische Informationen. Damit werden gemeinsame Eigenschaften nicht doppelt modelliert.

### 5.2 Relationen der Datenbank

Die Datenbank speichert sechs fachliche Tabellen: Ligen, Saisons, Wettbewerbe, Mannschaften, die Zuordnung zwischen Wettbewerb und Mannschaft sowie Spiele. Tabellenstände, Prognosen und Vergleiche werden aus diesen Grunddaten berechnet und nicht dauerhaft gespeichert.

```mermaid
erDiagram
    LIGA ||--o{ WETTBEWERB : enthaelt
    SAISON ||--o{ WETTBEWERB : bestimmt
    WETTBEWERB ||--o{ WETTBEWERB_MANNSCHAFT : besitzt
    MANNSCHAFT ||--o{ WETTBEWERB_MANNSCHAFT : nimmt_teil
    WETTBEWERB ||--o{ SPIEL : umfasst
    MANNSCHAFT ||--o{ SPIEL : ist_Heimteam
    MANNSCHAFT ||--o{ SPIEL : ist_Gastteam
```

Das Diagramm zeigt die logischen Beziehungen und nicht die vollständige physische Tabellendefinition.

| Relationale Entität | Inhalt |
| --- | --- |
| Liga | Liga-ID, Kürzel, Name. |
| Saison | Saison bzw. Startjahr. |
| Wettbewerb | Zuordnung zu einer Liga und Saison. |
| Mannschaft | Mannschafts-ID, Name, Kurzname. |
| Wettbewerb–Mannschaft | Verknüpfung der ID eines Wettbewerbs mit der ID einer Mannschaft. |
| Spiel | Spiel-ID, Wettbewerb, Heim- und Gastmannschaft, Spieltag, Spielbeginn, Tore und Abschlussstatus. |

Die Beziehung zwischen Wettbewerb und Mannschaft ist eine n:m-Beziehung. Sie wird über eine Zuordnungstabelle aufgelöst. Dadurch wird eine Mannschaft nicht für jeden Wettbewerb erneut angelegt.

### 5.3 Datenimport und Aktualisierung

1. Die Anwendung ermittelt die verfügbaren Ligen und Saisons.
2. Beim Laden eines Wettbewerbs wird geprüft, ob dessen Daten bereits lokal vorliegen.
3. Fehlende Daten werden über OpenLigaDB geladen und in fachliche Objekte umgewandelt.
4. Mannschaften und Spiele werden gemeinsam mit dem Wettbewerb gespeichert.
5. Die Register erhalten die geladenen Daten und berechnen ihre Ansichten.
6. Über **Aktualisieren** kann ein erneuter API-Abruf ausgelöst werden.

Beim regulären Laden werden vorhandene lokale Daten bevorzugt. Für die Saisonauswahl ist ein Rückgriff auf lokal gespeicherte Wettbewerbe vorgesehen, wenn die API nicht erreichbar ist. Die Transaktionslogik der Datenbank soll verhindern, dass bei einem Fehler nur Teile eines Wettbewerbs gespeichert bleiben.

## 6. Fachliche Logik und Prognoseverfahren

### 6.1 Tabellenberechnung

Für die Berechnung werden die abgeschlossenen Spiele bis zum gewählten Spieltag ausgewertet.

| Spielergebnis | Punkte |
| --- | ---: |
| Sieg | 3 |
| Unentschieden | 1 |
| Niederlage | 0 |

Für jede Mannschaft werden Spiele, Siege, Unentschieden, Niederlagen, Tore, Gegentore, Tordifferenz und Punkte ermittelt.

Die Sortierung erfolgt absteigend nach Punkten, Tordifferenz und erzielten Toren. Bei vollständiger Gleichheit wird für die technische Darstellung eine stabile Reihenfolge verwendet. Die vollständigen offiziellen Regeln für die Auflösung von Gleichständen sind nicht Gegenstand dieser Implementierung.

### 6.2 Mathematische Punktebereiche

Die mathematische Prognose hängt nicht von der statistischen Stärke einer Mannschaft ab.

Für eine Mannschaft mit aktuell P Punkten und n noch offenen Spielen bis einschließlich des Zielspieltags gilt:

```text
Minimale Punktzahl = P
Maximale Punktzahl = P + 3 × n
```

Nur noch offene Spiele bis zum ausgewählten Zielspieltag werden berücksichtigt. Die Prognose bezieht sich nicht automatisch auf sämtliche verbleibenden Spiele der Saison.

Beispiel: Eine Mannschaft hat 31 Punkte und ein offenes Spiel. Sie kann danach 31, 32 oder 34 Punkte besitzen. Der angezeigte Bereich lautet 31–34; nicht jede ganze Zahl innerhalb dieses Intervalls muss tatsächlich erreichbar sein.

### 6.3 Mathematische Platzbereiche

Die Mannschaften spielen gegeneinander. Deshalb können nicht alle Mannschaften unabhängig voneinander ihre maximale Punktzahl erreichen.

Für jedes offene Spiel existieren drei mögliche Ausgänge. Bei k offenen Spielen ergeben sich somit 3^k Kombinationen.

| Offene Spiele | Kombinationen |
| ---: | ---: |
| 1 | 3 |
| 9 | 19.683 |
| 10 | 59.049 |
| 18 | 387.420.489 |

Bei maximal zehn offenen Spielen werden alle Kombinationen der drei möglichen Spielausgänge betrachtet. Für jede Kombination wird eine mögliche Punkteverteilung ermittelt. Daraus ergeben sich die erreichbaren Platzbereiche. Unbekannte zukünftige Torverhältnisse werden vereinfacht berücksichtigt.

Bei mehr als zehn offenen Spielen wird eine schnellere, vereinfachte Bereichsprognose anhand der erreichbaren Punkte verwendet. Ihre Platzintervalle können weiter sein, weil die gegenseitigen Abhängigkeiten der Spiele nicht vollständig ausgewertet werden.

Der Grenzwert stellt einen Kompromiss zwischen Genauigkeit und Rechenzeit dar.

### 6.4 Statistische Spielprognose (Modell B)

Die statistische Prognose basiert auf den bisherigen Heim- und Auswärtsspielen der beteiligten Mannschaften derselben Saison.

Für die Erwartungswerte werden die durchschnittlich erzielten und kassierten Tore herangezogen:

- H: durchschnittlich erzielte Heimtore der Heimmannschaft.
- HG: durchschnittlich kassierte Heimtore der Heimmannschaft.
- A: durchschnittlich erzielte Auswärtstore der Gastmannschaft.
- AG: durchschnittlich kassierte Auswärtstore der Gastmannschaft.

```text
Erwartete Heimtore:     λH = (H + AG) / 2
Erwartete Auswärtstore: λA = (A + HG) / 2

Poisson-Wahrscheinlichkeit für k Tore:
P(X = k) = e^(-λ) × λ^k / k!
```

Aus den beiden Torverteilungen werden Wahrscheinlichkeiten möglicher Spielstände gebildet. Die Toranzahlen der beiden Mannschaften werden dabei als unabhängig modelliert. Durch Summierung der Spielstandwahrscheinlichkeiten entstehen die drei Ergebniswahrscheinlichkeiten:

- **1:** Heimsieg (Heimtore > Auswärtstore).
- **X:** Unentschieden (Heimtore = Auswärtstore).
- **2:** Auswärtssieg (Heimtore < Auswärtstore).

Die drei Wahrscheinlichkeiten werden als Prozentwerte angezeigt. Die Summe beträgt bis auf Rundungsabweichungen 100 %.

#### Konkretes Beispiel aus der Spielanalyse

Karlsruher SC – Dynamo Dresden, Saison 2026/2027, 16. Spieltag:

| Größe | Wert |
| --- | ---: |
| Heimstatistik (Tore / Gegentore) | 1,25 / 1,50 |
| Auswärtsstatistik (Tore / Gegentore) | 1,125 / 2,25 |
| Erwartete Heimtore | 1,750 |
| Erwartete Auswärtstore | 1,3125 |
| Wahrscheinlichkeit Heimsieg | 47,76 % |
| Wahrscheinlichkeit Unentschieden | 23,41 % |
| Wahrscheinlichkeit Auswärtssieg | 28,83 % |
| Tatsächliches Ergebnis | 3:4 |

Der Heimsieg war der wahrscheinlichste Einzelausgang. Tatsächlich gewann die Gastmannschaft. Das Beispiel zeigt, dass eine Wahrscheinlichkeit keine sichere Vorhersage darstellt.

### 6.5 Datenbasis und zeitlicher Stichtag

Die Ergebnisprognose ist frühestens ab dem 11. Spieltag verfügbar. Darüber hinaus muss für die Heimmannschaft eine ausreichende Heimstatistik und für die Gastmannschaft eine ausreichende Auswärtsstatistik vorliegen (jeweils mindestens fünf abgeschlossene Spiele im verwendeten Modell).

Für einen rückblickenden Prognoselauf werden nur abgeschlossene Begegnungen berücksichtigt, deren Spielbeginn vor dem ersten Spielbeginn des Zielspieltags liegt. Bei einem zukünftigen Spieltag wird der Stichtag zusätzlich auf die Gegenwart begrenzt.

Dadurch soll verhindert werden, dass ein bereits bekanntes Zielergebnis in seine eigene Vorhersage einfließt. Eine exakte Rekonstruktion des damaligen API-Datenstands ist jedoch nicht möglich, da keine historischen Datenbank-Snapshots gespeichert werden.

### 6.6 Statistische Tabellenprognose

Die wahrscheinlichsten Platzierungen dürfen nicht für jede Mannschaft isoliert übernommen werden. Andernfalls könnten mehrere Mannschaften denselben Platz erhalten.

Deshalb wird eine gemeinsame Prognosetabelle erstellt:

1. Vor dem Zielspieltag werden die aktuell verfügbaren Tabellenwerte und die Ergebniswahrscheinlichkeiten der relevanten Spiele bestimmt.
2. Für jedes zu prognostizierende Spiel wird ein Ausgang mit der höchsten Wahrscheinlichkeit gewählt.
3. Die daraus entstehenden Punkte werden den Mannschaften zugeordnet.
4. Da die konkrete Tordifferenz nicht als sicher vorhersagbar gilt, wird für die Sortierung ein vereinfachtes Ergebnis verwendet: Heimsieg 1:0, Remis 0:0, Auswärtssieg 0:1.
5. Die gesamte Tabelle wird nach denselben Kriterien wie die Ist-Tabelle sortiert.

Dadurch entsteht eine konsistente Reihenfolge mit genau einer Mannschaft pro Tabellenposition.

Bei der statistischen Szenarioauswertung können außerdem Wahrscheinlichkeiten für einzelne Tabellenplätze berechnet werden. Unter der Modellannahme unabhängiger Spiele wird die Wahrscheinlichkeit einer Kombination aus dem Produkt der einzelnen Ergebniswahrscheinlichkeiten ermittelt. Die Gewichte aller Szenarien, in denen eine Mannschaft einen bestimmten Platz erreicht, ergeben die geschätzte Wahrscheinlichkeit für diesen Platz.

Der angezeigte Prognoseplatz stammt aus der gemeinsamen Prognosetabelle; seine Platzwahrscheinlichkeit beschreibt dagegen die Wahrscheinlichkeit, dass die Mannschaft genau diesen Platz erreicht. Beide Angaben beantworten daher unterschiedliche Fragen. Die wahrscheinlichsten Einzelplätze sind nicht notwendigerweise eine gemeinsam realisierbare Tabelle.

### 6.7 Rückblickende Auswertung

Für einen bereits vollständig gespielten Spieltag werden die tatsächliche Tabelle und die statistische Prognose auf Basis der Daten vor diesem Spieltag gegenübergestellt. Die mathematischen Min-/Max-Bereiche werden in dieser Ansicht nicht angezeigt.

Eine richtige Platzprognose wird farblich hervorgehoben. Mannschaften mit gleicher Punktzahl, Tordifferenz und Anzahl erzielter Tore werden bei der Bewertung als gleichrangig behandelt. Die Spalte **Abw.** zeigt die absolute Abweichung vom tatsächlichen bzw. einem fachlich gleichwertigen Tabellenplatz.

Die Platzprognose wird nicht mit einer Prognose des exakten Spielergebnisses verwechselt: Richtige Tabellenplätze sind auch bei einzelnen falsch vorhergesagten Spielen möglich.

### 6.8 Vergleich zweier Spieltage

Der Vergleichsservice ermittelt zu zwei gewählten Spieltagen die jeweiligen Tabellen und verknüpft die Tabelleneinträge anhand der Mannschafts-ID.

```text
Platzveränderung = Platz am ersten Spieltag − Platz am zweiten Spieltag
Punktveränderung = Punkte am zweiten Spieltag − Punkte am ersten Spieltag
```

Beispiel: Eine Mannschaft verbessert sich von Platz 5 auf Platz 1 und sammelt zwölf zusätzliche Punkte. Die Platzveränderung beträgt +4, die Punktveränderung +12.

Die Auswahl stellt sicher, dass der erste Spieltag nicht nach dem zweiten liegt.

## 7. Benutzeroberfläche und Programmablauf

Das Hauptfenster enthält die Auswahl von Liga und Saison, den Aktualisierungsbutton, eine Registeransicht und eine Statusleiste.

### 7.1 Register „Spiele“

- Anzeige des Spielplans eines ausgewählten Spieltags.
- Darstellung von Datum, Uhrzeit, Mannschaften, Ergebnis und Abschlussstatus.
- Tabellenplatz vor dem Prognosestichtag in Klammern am jeweiligen Mannschaftsnamen.
- Platzdifferenz als Platz der Gastmannschaft minus Platz der Heimmannschaft.
- Ergebniswahrscheinlichkeiten als 1, X und 2 sowie Kennzeichnung des wahrscheinlichsten Ausgangs.
- Farbige Bewertung bereits gespielter Begegnungen und Anzeige einer Trefferquote.

Bei gleich hohen maximalen Wahrscheinlichkeiten werden mehrere mögliche Ausgänge angezeigt; ein Treffer wird entsprechend anteilig gezählt.

Screenshot: ![Register Spiele](assets/screenshots/spiele.png)

### 7.2 Register „Tabelle & Prognose“

Das Register verbindet die tatsächliche Tabelle mit den Prognosen. Neben den üblichen Tabellenwerten zeigt es – sofern verfügbar – minimale und maximale Punkte, einen mathematischen Platzbereich, die statistisch prognostizierte Position und deren Wahrscheinlichkeit.

Bei bereits abgeschlossenen Spieltagen wird die rückblickende Prognose dargestellt und mit der tatsächlichen Platzierung verglichen. Richtige Platzprognosen werden grün gekennzeichnet.

Screenshot: ![Register Tabelle und Prognose](assets/screenshots/tabelle.png)

### 7.3 Register „Vergleich“

Die Benutzerin oder der Benutzer wählt zwei Spieltage derselben Saison. Für jede Mannschaft werden beide Positionen, beide Punktestände sowie deren Veränderungen angezeigt. Verbesserte Positionen sind grün, verschlechterte rot hervorgehoben.

Screenshot: ![Register Vergleich](assets/screenshots/vergleich.png)

## 8. Modellvergleich und Backtesting

### 8.1 Untersuchungsansatz

Im Laufe der Entwicklung wurden mehrere Prognosemodelle entwickelt und anhand historischer Spiele geprüft. Die Modelle wurden mit demselben Ziel verglichen: möglichst aussagekräftige Wahrscheinlichkeiten für Heimsieg, Unentschieden und Auswärtssieg zu liefern.

Erprobte Ansätze waren:

| Modell | Grundlage |
| --- | --- |
| B | Gesamte verfügbare Torstatistik der Saison. |
| C | Torstatistik der letzten fünf Spiele. |
| D | Zeitlich gewichtete Torstatistik. |
| E | Relative Stärke bzw. Kombination von Statistikmerkmalen. |
| F1 | Historische Ergebnisverteilung in Abhängigkeit von der Tabellenplatzdifferenz. |
| F2a / F2b | Ergebnisse direkter Begegnungen, mit und ohne Berücksichtigung des Heimrechts. |
| G1–G6 | Verschieden gewichtete Kombinationen aus Torstatistik, Tabellenplatz und Direktvergleich. |
| N1–N3 | Einfache Referenzmodelle, z. B. immer Heimsieg, Gleichverteilung oder allgemeine Ligastatistik. |

Die Skripte im Verzeichnis `experimente/` ermöglichen die getrennte Untersuchung von Einzelspielprognosen und Tabellenprognosen.

### 8.2 Bewertungskriterien

**Trefferquote:** Anteil richtig vorhergesagter Spielausgänge beziehungsweise Tabellenplätze. Bei mehreren exakt gleich wahrscheinlichen Spielausgängen wird die Trefferanzahl entsprechend anteilig gewertet.

**Brier Score:** mittlere Summe der quadratischen Abweichungen zwischen den vorhergesagten Wahrscheinlichkeiten und dem tatsächlich eingetretenen Ergebnis. Bei den drei Spielausgängen gilt:

```text
BS = (1 / n) × Σ [(p1 − y1)² + (pX − yX)² + (p2 − y2)²]
```

Dabei ist y für das eingetretene Ergebnis 1 und für die anderen Ergebnisse 0. Ein kleinerer Brier Score ist besser. In dieser Definition liegt der Wertebereich für Spielausgänge zwischen 0 und 2. Eine hohe Trefferquote und ein guter Brier Score müssen nicht zusammenfallen.

Für Platzprognosen kommen weitere Kriterien hinzu:

- Anzahl exakt richtiger Platzprognosen.
- Anteil der Prognosen mit höchstens einem bzw. zwei Plätzen Abweichung.
- Mittlere absolute Abweichung (MAE) der vorhergesagten Tabellenpositionen.
- Brier Score der Platzwahrscheinlichkeiten.

### 8.3 Ergebnisse der Einzelspielprognose

Auswertung der Saison 2025/2026 auf den jeweils gemeinsam bewerteten Spielen. Die nachfolgenden Zahlen stammen aus dem während der Entwicklung protokollierten Backtesting. Bei gleicher maximaler Wahrscheinlichkeit wurde anteilig gewertet.

| Liga | Spiele | Modell B: Trefferquote | Modell B: Brier | N3: Trefferquote | N3: Brier |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1. Bundesliga | 210 | 50,00 % | 0,6088 | 43,81 % | 0,6503 |
| 2. Bundesliga | 214 | 41,82 % | 0,6420 | 46,73 % | 0,6435 |
| 3. Liga | 278 | 53,24 % | 0,6120 | 47,48 % | 0,6351 |

N3 vergibt die historisch ermittelten allgemeinen Ergebniswahrscheinlichkeiten der jeweiligen Liga unabhängig von den beteiligten Mannschaften. Modell B hatte in diesem Vergleich in allen Ligen einen niedrigeren Brier Score als N3. In der 2. Bundesliga lag seine Trefferquote jedoch unter der einfachen Referenz.

Kombinierte Modelle lieferten teilweise bessere Ergebnisse. Beispielsweise erreichte G6 in der 1. Bundesliga einen Brier Score von 0,6026 und G2 in der 2. Bundesliga 0,6406. Direkte Begegnungen waren insbesondere in der 3. Liga häufig nicht in ausreichender Anzahl verfügbar.

### 8.4 Ergebnisse der Tabellenprognose

Auswertung der Saison 2025/2026 für Modell B:

| Liga | Bewertete Spieltage | Platzprognosen | Exakt richtig | Abw. ≤ 2 Plätze | MAE | Brier |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1. Bundesliga | 20 | 360 | 57,22 % | 95,00 % | 0,653 | 0,5194 |
| 2. Bundesliga | 23 | 414 | 37,92 % | 86,23 % | 1,101 | 0,6388 |
| 3. Liga | 27 | 540 | 45,56 % | 90,93 % | 0,900 | 0,6020 |

Im Vergleich wurde unter anderem ein vereinfachtes Referenzmodell untersucht, bei dem sich die Tabelle überhaupt nicht verändert (N1). Dieses Modell erreichte in der genannten Saison eine MAE von 0,592, 0,889 beziehungsweise 0,778 und war damit in diesem Kriterium besser als Modell B.

Diese Ergebnisse zeigen, dass Tabellenplätze kurzfristig häufig stabil bleiben und die vorhandenen statistischen Modelle nicht in jedem Bewertungskriterium einen Mehrwert gegenüber einfachen Referenzmodellen erreichen.

Die untersuchten Spieltage wurden abhängig von der Verfügbarkeit ausreichender Daten ausgewählt. Die saisonübergreifende Untersuchung weiterer Spieltage der Saison 2026/2027 ergänzte den Vergleich, stellte aufgrund der kleineren Stichprobe aber keine abschließende Validierung dar.

### 8.5 Auswahl des endgültigen Modells

Für die endgültige Anwendung wurde **Modell B (Torstatistik der aktuellen Saison)** für alle drei Ligen gewählt.

Die ausschlaggebenden Gründe waren:

- Die Wahrscheinlichkeiten beruhen auf einer verständlichen und nachvollziehbaren Datenbasis.
- Es werden keine umfangreichen historischen Direktvergleiche vorausgesetzt.
- Die Modellvergleiche ergaben keinen durchgängig überlegenen komplexeren Ansatz.
- Das Modell ist für Spielprognose und Tabellenprognose einheitlich einsetzbar.
- Die Anwendung bleibt übersichtlich und wartbar.

Die experimentellen Modelle werden nicht gelöscht. Sie stehen für spätere Untersuchungen zur Verfügung.

## 9. Testkonzept und Testergebnisse

### 9.1 Automatisierte Tests

Die automatisierten Tests befinden sich im Verzeichnis `tests/` und werden mit `unittest` ausgeführt.

| Testmodul | Abgedeckter Bereich |
| --- | --- |
| `test_datenbank_service.py` | Initialisierung, Speicherung, Laden, Aktualisierung, Duplikatvermeidung, Filterung und Rollback. |
| `test_tabellen_service.py` | Auswertung von Spielergebnissen, Punktevergabe und Tabellenberechnung. |
| `test_prognose_service.py` | Punkte- und Platzbereiche, offene Spiele, statistische Prognose und Grenzfälle. |
| `test_spielwahrscheinlichkeit_service.py` | Ergebniswahrscheinlichkeiten und unzureichende Statistikdaten. |
| `test_spielprognose_service.py` | Anwendung des Prognosemodells auf einen Spieltag. |
| `test_vergleich_service.py` | Vergleich der Punkte und Positionen zweier Tabellenstände. |

Testaufruf:

```powershell
python -m unittest discover -s tests -v
```

### 9.2 Manuelle Funktions- und Fehlerfallprüfungen

Die grafische Oberfläche wurde separat getestet. Zu den Prüfschwerpunkten gehörten die Auswahl von Liga und Saison, das Laden und Aktualisieren der Daten, die drei Register, die Darstellung der Prognosen, die Begrenzung der Vergleichsspieltage sowie das Verhalten bei fehlenden Daten und Fehlerfällen.

### 9.3 Abschließendes Testergebnis

| Prüfart | Anzahl | Ergebnis |
| --- | ---: | --- |
| Automatisierte Unit-Tests | 63 | Bestanden |
| Manuelle Funktionsprüfungen | 21 | Bestanden |
| Manuelle Fehlerfallprüfungen | 6 | Bestanden |
| **Gesamt** | **90** | **Bestanden** |

Die Angaben beziehen sich auf die dokumentierten Testdurchläufe auf dem Entwicklungsrechner. Ein unabhängiger Installationstest auf einem neu eingerichteten System sowie gezielte destruktive Datenbanktests wurden nicht durchgeführt.

## 10. Installation und Ausführung

Vorausgesetzt werden Python 3.14 mit Tkinter und der Zugriff auf das Projektverzeichnis. Für den erstmaligen Abruf von Wettbewerbsdaten und spätere Aktualisierungen ist eine Internetverbindung erforderlich.

In PowerShell werden aus dem Projektverzeichnis folgende Befehle ausgeführt:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Beim ersten Start wird die lokale Datenbank initialisiert. Die benötigten Wettbewerbsdaten werden beim Laden importiert. Die Benutzeroberfläche ermöglicht den Wechsel zwischen Ligen, Saisons und Spieltagen.

Der Anwendungsstart ist auch direkt über den Interpreter der virtuellen Umgebung möglich:

```powershell
.\.venv\Scripts\python.exe main.py
```

## 11. Einschränkungen und mögliche Erweiterungen

### 11.1 Bekannte Einschränkungen

**Datenqualität:** OpenLigaDB enthält bei einzelnen historischen Wettbewerben unvollständige oder widersprüchliche Daten. Bei der 3. Liga konnten insbesondere die Saisons 2021/2022 und 2022/2023 nicht ohne Weiteres vollständig für die historische Modelluntersuchung importiert werden. Für ein Spiel der Saison 2024/2025 mit vorhandenen Endergebnisdaten, aber fehlerhaftem Abschlussstatus wurde eine gezielte lokale Datenkorrektur vorgesehen. Eine erneute API-Aktualisierung kann lokale Korrekturen überschreiben.

**Statistische Modellannahmen:** Verletzungen, Sperren, aktuelle Aufstellungen, Spielermotivation und Trainerwechsel werden nicht berücksichtigt. Die angenommene Unabhängigkeit von Toren und Spielen ist eine Vereinfachung.

**Unentschieden:** In der durchgeführten Untersuchung der Saison 2025/2026 war ein Unentschieden zwar regelmäßig eingetreten, wurde von den untersuchten statistischen Modellen jedoch in keinem der 702 gemeinsam bewerteten Spiele als wahrscheinlichster Ausgang gewählt. Das bedeutet nicht, dass die Modelle Unentschieden eine Wahrscheinlichkeit von null zuweisen.

**Frühe Saisonphase:** Bei wenigen abgeschlossenen Heim- und Auswärtsspielen ist keine ausreichend belastbare Torstatistik vorhanden. Deshalb werden statistische Prognosen nicht zu jedem Spieltag und nicht zwingend für jedes Spiel angezeigt.

**Tabellenberechnung:** Die Sortierung und die Behandlung zukünftiger Tordifferenzen sind vereinfacht. Die mathematischen Platzbereiche bei vielen offenen Spielen sind lediglich Näherungen.

**Zeitbezug:** Rückblicke verwenden die aktuell gespeicherten Daten und den Spielbeginn als zeitliches Abgrenzungskriterium. Ohne historische Snapshots lässt sich der Informationsstand zu einem früheren Zeitpunkt nicht vollständig rekonstruieren.

**Rechenaufwand:** Die vollständige Szenarioanalyse wächst exponentiell mit der Zahl offener Spiele. Deshalb wird sie auf maximal zehn offene Spiele begrenzt.

### 11.2 Mögliche Erweiterungen

- Weitere Backtesting-Daten und saisonübergreifende Validierung.
- Verbesserung der Vorhersagewahrscheinlichkeiten für Unentschieden.
- Erweiterte statistische Modelle unter Berücksichtigung zusätzlicher Mannschaftsmerkmale.
- Präzisere Abbildung offizieller Gleichstandsregeln.
- Grafische Darstellung der Entwicklung von Tabellenplätzen und Wahrscheinlichkeiten.
- Verbesserte Behandlung unvollständiger API-Daten und dauerhafte Verwaltung von Datenkorrekturen.
- Optimierung der Szenarioanalyse und Installationstest in einer unabhängigen Umgebung.

## 12. Fazit

Mit Bundesliga Analyzer 2.0 wurde eine funktionsfähige Python-Desktop-Anwendung entwickelt, die Daten aus einer externen API übernimmt, relational speichert und für fachliche Analysen verarbeitet. Die Anwendung umfasst die Einzelspielprognose, die Tabellenberechnung, die mathematische und statistische Platzprognose sowie den Vergleich zweier Spieltage.

Besonders wichtig war die Trennung von Benutzeroberfläche, Datenmodellen, Datenzugriff und Berechnungslogik. Dadurch können einzelne Komponenten unabhängig getestet und neue Prognosemodelle untersucht werden.

Das Backtesting hat gezeigt, dass komplexere Prognosemodelle nicht automatisch zuverlässiger sind und dass ein Vergleich mit einfachen Referenzmodellen notwendig ist. Die Entscheidung für die Torstatistik berücksichtigt daher sowohl die erzielten Ergebnisse als auch die Verständlichkeit und Wartbarkeit der Anwendung.

Das Projekt verbindet die im Python-Kurs behandelten Grundlagen mit objektorientierter Programmierung, Datenbanken, REST-Kommunikation, GUI-Entwicklung, Hintergrundverarbeitung, mathematischer Modellierung und Softwaretests.

## Quellen

- [OpenLigaDB](https://www.openligadb.de/) – Datenquelle für Ligen, Mannschaften und Begegnungen.
- [Python-Dokumentation](https://docs.python.org/3/) – Referenz zur Python-Standardbibliothek.
- [SQLite-Dokumentation](https://www.sqlite.org/docs.html) – Referenz zur relationalen Datenbank.
- Eigene Implementierung, Testprotokolle und Backtesting-Ausgaben des Projekts.
