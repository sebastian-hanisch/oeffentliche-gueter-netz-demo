# Öffentliche Güter im Netz: wer trägt bei, wer fährt mit? – Streamlit-Demo

<!-- TODO nach dem Deploy: direkt hierher den Live-Link setzen (Leerzeile davor und danach):
**[→ Demo live ausprobieren](https://sebastianhanisch-oeffentliche-gueter-netz-demo.streamlit.app/)** -->

Zweites Stück der Reihe **Spiele auf Netzen** in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“ (Vorgänger: [netzwerkspiel-demo](https://github.com/sebastian-hanisch/netzwerkspiel-demo), Kante *Komplement gegen Substitut*; geplante Folge: Zahlungsketten, Netzbildung). Anders als die Fall-Demos zeigt sie **ein** Verfahren an einem wachsenden Beispiel: das **Best-Shot-Spiel** auf einem Netz nach Bramoullé und Kranton. Vehikel: ein synthetisches Netz von Betrieben, die ein Gemeinschaftsgut (eine Rampe, ein Zollzugang, ein Tracking-Dienst) selbst bereitstellen oder bei einem bereitstellenden Nachbarn mitnutzen können. Es gibt keine Daten echter Betriebe.

## Warum dieses Problem

Wo mehrere Betriebe von einem Gemeinschaftsgut profitieren, trägt im Gleichgewicht nur ein Teil die Kosten, die anderen **fahren mit**. Welche das sind, legt keine Regel fest: Ein Gleichgewicht ist eine **maximale unabhängige Menge** des Netzes, und davon gibt es meist viele, mit verschieden vielen Bereitstellern. Die Demo zeigt, wie viel an dieser **Gleichgewichtsauswahl** hängt, welches Gleichgewicht einfache Dynamiken erreichen (die **Hubs** sollten beitragen) und was passiert, wenn das Gut nur teilweise ersetzbar ist (kontinuierliche **Substitute**, Schwelle q = 1).

## Befunde und Korrekturen gegenüber dem Plan

- **Die Aussage „Gleichgewichte = maximale unabhängige Mengen“** bestätigt sich in jedem Netz (siehe Verifikation). Der Plan nannte „größte gegen kleinste Gleichgewichtsmenge, Median 1,5“ aus einer Vormessung mit anderen Netzgeneratoren; mit den Netzen dieser Demo liegt der Median je nach Art und Größe zwischen 1,33 und 2,00 (Tabelle 1).
- **„Mehr Verbindung kann schaden“** kommt vor, aber selten bei einer zufällig hinzugefügten Kante (höchstens 2,5 % der Netze je Zelle, Tabelle 1): Der Hook ist die Gleichgewichtsauswahl, nicht dieses Paradox.
- **Hybride Gleichgewichte der kontinuierlichen Fassung werden nicht berichtet.** Bei δ = 1 bilden zwei Nachbarn mit $x_i + x_j = 1$ ein Kontinuum; die Stützmengen-Aufzählung zählt solche Mengen nur als singulär. Aussagen zu Anteil und Stabilität hybrider Gleichgewichte (Bramoullé und Kranton 2007) sind nicht nachgemessen.

## Modell

Betrieb $i$ wählt $s_i \in \{0, 1\}$ (bereitstellen), Nutzen $u_i = \max(s_i, \max_{j \sim i} s_j) - c\, s_i$ mit $0 < c < 1$. Gleichgewicht genau dann, wenn $S = \{i : s_i = 1\}$ unabhängig und dominierend ist (maximale unabhängige Menge); Wohlfahrt $n - c|S|$. Das beste Gleichgewicht hat $i$ Bereitsteller (kleinste solche Menge), das schlechteste $\alpha$. Kontinuierlich: $x_i = \max(0, 1 - \delta \sum_j a_{ij} x_j)$, ein Potentialspiel; Stärke $q = \delta|\lambda_{\min}(A)|$. Alle Formeln stehen im 📐-Expander der App. Netzarten und Parameter wie in `netzwerkspiel-demo` (Zufall p = 0,25, skalenfrei m = 2, Kleinwelt k = 4 und β = 0,2; der Generator ist wortgleich übernommen, ein Test prüft die Gleichheit).

## Methodik

Die Ergebnisansicht zeigt ein wählbares Gleichgewicht (bestes, schlechtestes, von der asynchronen Antwort erreichtes, von „Hubs zuerst“ erreichtes) im Netz; drei Experimente rechnen über feste Seeds (`SWEEP_SEEDS`, je 40 Netze):

1. **Gleichgewichtsauswahl:** Verhältnis größtes gegen kleinstes Gleichgewicht über die Netzgröße, Verteilung der Gleichgewichte im gewählten Netz.
2. **Welches Gleichgewicht entsteht?** Asynchrone beste Antwort (Start leer und zufällig), „Hubs zuerst“, „kleinster Grad zuerst“, simultane beste Antwort.
3. **Substitute:** Gleichgewicht der kontinuierlichen Fassung und Anteil der Netze mit genau einem Gleichgewicht über q.

## Befunde (gemessen, keine Behauptungen)

Alle Zahlen sind in `tests/test_claims.py` nachgerechnet; die Tabellen werden dort Zeile für Zeile gegen diese Datei geprüft (`tools/readme_rows.py` erzeugt sie). Netze der Tabellen 1 und 2: 5 feste Seeds × 40 Netze je Zelle; Tabelle 3: n = 8, 5 Seeds × 20 Netze.

**Standardeinstellung** (Zufallsnetz, n = 12, c = 0,4, Seed 35): 17 Gleichgewichte mit 3 bis 5 Bereitstellern. Im besten Gleichgewicht ist die Wohlfahrt 10,80, im schlechtesten 10,00 (7,4 % darunter). Die asynchrone Antwort erreicht nach 2 Runden ein Gleichgewicht mit 3 Bereitstellern, „Hubs zuerst“ eines mit 4.

**Gleichgewichte = maximale unabhängige Mengen:** In 240 von 240 Netzen (n = 14, drei Netzarten) ergibt die Aufzählung aller 2¹⁴ Mengen (Bereitsteller ohne bereitstellenden Nachbarn, Nichtbereitsteller mit mindestens einem) dieselbe Liste wie Bron–Kerbosch auf dem Komplementnetz.

**Tabelle 1: Gleichgewichtsauswahl.** Verhältnis der Größe des schlechtesten zur Größe des besten Gleichgewichts über alle 200 Netze je Zeile (Median und 90-%-Quantil); Anteil der Netze mit einem Verhältnis über 1; Anteil der Netze, in denen eine zusätzliche zufällige Kante das beste oder das schlechteste Gleichgewicht verschlechtert (eine Kante je Netz).

| Netzart | n | Median | 90-%-Quantil | Verhältnis > 1 | zusätzliche Kante schadet |
|---|---|---|---|---|---|
| Zufallsnetz | 8 | 1,33 | 2,00 | 83,0 % | 1,5 % |
| Zufallsnetz | 12 | 1,50 | 2,00 | 100,0 % | 2,0 % |
| Zufallsnetz | 16 | 1,75 | 2,00 | 100,0 % | 1,0 % |
| Zufallsnetz | 20 | 1,80 | 2,25 | 100,0 % | 1,0 % |
| Zufallsnetz | 24 | 1,80 | 2,25 | 100,0 % | 1,0 % |
| Skalenfreies Netz (Hubs) | 8 | 2,00 | 4,00 | 96,5 % | 0,5 % |
| Skalenfreies Netz (Hubs) | 12 | 2,00 | 3,00 | 100,0 % | 0,5 % |
| Skalenfreies Netz (Hubs) | 16 | 2,00 | 3,00 | 100,0 % | 1,0 % |
| Skalenfreies Netz (Hubs) | 20 | 2,00 | 2,50 | 100,0 % | 0,0 % |
| Skalenfreies Netz (Hubs) | 24 | 2,00 | 2,60 | 100,0 % | 2,0 % |
| Kleinwelt-Netz | 8 | 1,50 | 1,50 | 92,5 % | 0,0 % |
| Kleinwelt-Netz | 12 | 1,33 | 1,67 | 100,0 % | 0,0 % |
| Kleinwelt-Netz | 16 | 1,50 | 2,00 | 100,0 % | 0,0 % |
| Kleinwelt-Netz | 20 | 1,68 | 2,00 | 100,0 % | 1,0 % |
| Kleinwelt-Netz | 24 | 1,80 | 2,00 | 100,0 % | 2,5 % |

Ab n = 12 hatte in allen 200 untersuchten Netzen je Zeile das schlechteste Gleichgewicht mehr Bereitsteller als das beste (ein Auswahlproblem); als Aussage über alle Netze gilt das nicht, vollständige Netze oder getrennte Paare haben lauter gleich große Gleichgewichte. Im skalenfreien Netz ist der Median bei jeder Größe am höchsten (2,00); im Zufalls- und im Kleinwelt-Netz steigt er ab n = 12 nicht fallend mit n (Zufallsnetz: 1,50 / 1,75 / 1,80 / 1,80).

**Tabelle 2: Welches Gleichgewicht entsteht?** n = 14. *Lage* = (|S| − i)/(α − i) im Mittel über die Netze: 0 = bestes, 1 = schlechtestes Gleichgewicht; *trifft das beste* = Anteil der Netze, in denen die Regel ein Gleichgewicht mit der kleinsten Größe erreicht.

| Netzart | Regel | Lage | trifft das beste |
|---|---|---|---|
| Zufallsnetz | asynchrone Antwort, Start leer | 0,68 | 10,0 % |
| Zufallsnetz | asynchrone Antwort, Zufallsstart | 0,66 | 12,5 % |
| Zufallsnetz | Hubs zuerst | 0,29 | 45,5 % |
| Zufallsnetz | kleinster Grad zuerst | 0,91 | 2,0 % |
| Zufallsnetz | simultane beste Antwort: Zyklus | – | 100,0 % |
| Skalenfreies Netz (Hubs) | asynchrone Antwort, Start leer | 0,65 | 11,0 % |
| Skalenfreies Netz (Hubs) | asynchrone Antwort, Zufallsstart | 0,67 | 12,0 % |
| Skalenfreies Netz (Hubs) | Hubs zuerst | 0,19 | 60,5 % |
| Skalenfreies Netz (Hubs) | kleinster Grad zuerst | 0,94 | 1,0 % |
| Skalenfreies Netz (Hubs) | simultane beste Antwort: Zyklus | – | 100,0 % |
| Kleinwelt-Netz | asynchrone Antwort, Start leer | 0,64 | 10,5 % |
| Kleinwelt-Netz | asynchrone Antwort, Zufallsstart | 0,60 | 13,0 % |
| Kleinwelt-Netz | Hubs zuerst | 0,38 | 31,5 % |
| Kleinwelt-Netz | kleinster Grad zuerst | 0,89 | 1,5 % |
| Kleinwelt-Netz | simultane beste Antwort: Zyklus | – | 100,0 % |

In der letzten Zeile je Netzart steht der Anteil der Netze, in denen die gleichzeitige beste Antwort ab dem leeren Netz in einen Zyklus läuft (nie in ein Gleichgewicht). Dass „Hubs zuerst“ am besten abschneidet, ist ein **Messbefund an einer Heuristik** (Greedy nach Grad), kein Satz; im Kleinwelt-Netz, wo etwa die Hälfte der Betriebe denselben Grad hat, ist der Vorsprung am kleinsten (31,5 % Treffer gegen 45,5 und 60,5 %). Dass die asynchrone Antwort in jedem untersuchten Netz in einem Gleichgewicht endete, ist für alle 207 Graphen mit 2 bis 6 Knoten durch Aufzählung des Beste-Antwort-Graphen bestätigt (er hat keinen Zyklus); ein allgemeiner Beweis ist hier nicht geführt.

**Tabelle 3: Eindeutigkeit bei Substituten.** Anteil der Netze mit genau einem Gleichgewicht (Stützmengen-Aufzählung, n = 8) nach q = δ·|λ_min|; Netze ohne Kante sind ausgelassen (beim Zufallsnetz eines von 100).

| Netzart | q = 0,5 | q = 0,9 | q = 1,1 | q = 1,5 | q = 3,0 |
|---|---|---|---|---|---|
| Zufallsnetz | 100,0 % | 100,0 % | 72,8 % | 26,2 % | 0,0 % |
| Skalenfreies Netz (Hubs) | 100,0 % | 100,0 % | 99,0 % | 68,0 % | 0,0 % |
| Kleinwelt-Netz | 100,0 % | 100,0 % | 84,0 % | 14,0 % | 0,0 % |

Unter q = 1 ist das Gleichgewicht in jedem Netz eindeutig (I + δA ist dann positiv definit, das Potential streng konkav), darüber nimmt der Anteil mit q ab; bei q = 3,0 hatte in allen untersuchten Netzen mit mindestens einer Kante jedes mehrere Gleichgewichte (als Satz nicht belegt). Bei δ = 1 stimmen in 60 von 60 Netzen die spezialisierten Gleichgewichte (alle $x_i \in \{0, 1\}$) mit den maximalen unabhängigen Mengen überein, und der größte Gesamtaufwand über alle isolierten Gleichgewichte ist gleich α.

## Ehrliche Grenzen

- **Binäre Entscheidung, gleiche Kosten und Nutzen für alle,** feste Netze, bekannte Nachbarn, keine Verhandlung und keine Kostenteilung (Ausgleichszahlungen würden die Gleichgewichte verschieben).
- **Kontinuierliche Fassung:** Aussagen zu hybriden Gleichgewichten und ihrer Stabilität fehlen (siehe oben). Die Eindeutigkeitsschwelle q = 1 ist eigene Herleitung (positive Definitheit) und durch Aufzählung auf n = 8 bestätigt; „genau dann“ für größere Netze ist nicht nachgemessen.
- **Heuristikbefund:** Die Rangfolge der Regeln gilt für diese drei Netzarten bei n = 14; sie ist kein Satz über Greedy-Verfahren.
- **Synthetische Netze mit festen Parametern:** Die Quoten gelten für diese Netzarten und die genannten n, nicht für echte Betriebe; ihre Höhe hängt am Generator.
- **Literatur:** Alle Angaben beruhen auf Titel, Abstract und Sekundärquellen, nicht auf Volltexten. Elliott und Golub (2019, kontinuierliche öffentliche Güter mit Komplement-Struktur) sind nur Einordnung und nicht nachgebaut.
- **Gleichgewichtsauswahl ist NP-schwer** (kleinste und größte maximale unabhängige Menge); die Demo zählt bis n = 30 alles auf und sagt über größere Netze nichts.

## Verifikation

- **Kern:** Gleichgewichte, Prüfer, Dynamik und Greedy gegen Handrechnung (Weg mit 3 Knoten: {1} und {0, 2}; Stern: Hub und vier Blätter; Dreieck; Kreis mit 5 Knoten; Paar bei δ = 1/2 und δ = 2).
- **Orakel (anderer Rechenweg):** Aufzählung aller Teilmengen mit dem Nutzen und der Einzelabweichung jedes Betriebs für jedes c; networkx (maximale Cliquen des Komplements); Aufzählung aller 2ⁿ Mengen; Brute Force über alle unabhängigen dominierenden Mengen; Stützmengen-Aufzählung und `scipy` (L-BFGS-B) für die kontinuierliche Fassung; Aufzählung des Beste-Antwort-Graphen aller 207 Graphen mit 2 bis 6 Knoten auf Zyklen (Kahn); Gleichheit der Netzgeneratoren mit denen von `netzwerkspiel-demo`.
- **Eigenschaftstests:** Umbenennen der Knoten, jedes Gleichgewicht ist unabhängig, dominierend und gegen Einzelabweichung stabil, keine maximale Menge enthält eine andere, isolierter Knoten, vollständiges und leeres Netz, Stern, Dynamiken enden in Gleichgewichten, Wohlfahrt monoton in c, Gleichgewichte hängen nicht von c ab, Substitute (Grenzwert δ → 0, Fixpunkt der besten Antwort, Potential).
- **Randfälle:** n = 1, n = 2, leeres Netz, Gleichstand in der Wahl, Grenzen inklusive, Grenzen der Aufzählung, Worst-Case bei n = 30.
- **Verdikte** als reine Funktionen an handgesetzten Werten; **Presets, Layout, AppTest-Rauchtest** (jeder Button, jeder Regler an Minimum und Maximum), **Footer**, **Laufzeit-Importe**.
- **Behauptungen:** `tests/test_claims.py` rechnet jede Zahl dieser Datei nach.
- **Umfang:** 90 Tests, Laufzeit in der letzten Messung 2 Minuten 43 Sekunden bei ausgelastetem Rechner, abhängig von der Last (AppTest, Orakel mit scipy und networkx); `tools/readme_rows.py` ist kein Test, sondern erzeugt die Tabellen, die `test_claims.py` prüft.
- **Nicht gelaufen:** Mutationstests (seit 2026-10-28 nicht mehr Teil des Ablaufs); die Aussagenprüfung durch unabhängige Prüfer steht noch aus.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App: Ergebnis, Kernfrage, drei Experimente, Grenzen, Formeln |
| `ogn_algorithm.py` | Kern: maximale unabhängige Mengen, Prüfer, Dynamik, Greedy, Substitute |
| `ogn_constants.py` | Regler-Grenzen, Netzparameter, Sweep-Seeds, Presets |
| `ogn_evaluation.py` | Analyse, Sweeps über feste Netze, Verdikte (reine Funktionen) |
| `ogn_layout.py` | Fester Kopf (Stylesheet) |
| `ogn_presets.py` | Permalink (Begrenzen), Presets, Zufalls-Seed-Button, Auswahlregler |
| `ogn_scenario.py` | Netzgeneratoren (wortgleich aus `netzwerkspiel-demo`), Kreis-Layout |
| `ogn_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `tools/readme_rows.py` | erzeugt die README-Tabellen über dieselben Funktionen wie die App |
| `requirements-dev.txt` | Laufzeit plus pytest, scipy und networkx (nur für Gegenproben) |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `tests/` | Mini-Instanzen, Orakel, Eigenschaften, Randfälle, Claims, Presets, Layout, AppTest, Footer, Laufzeit-Importe |

## Bewusst nicht umgesetzt

- **Hybride Gleichgewichte und Stabilität** der kontinuierlichen Fassung; **gerichtete Netze** (dort ersetzen Kerne die maximalen unabhängigen Mengen).
- **Kontinuierliche öffentliche Güter mit Komplement-Struktur** (Elliott und Golub) und der Zusammenhang zum Planer-Vergleich in `netzwerkspiel-demo`.
- **Ausgleichszahlungen und Verhandlung** über die Kosten (Linie Regeln setzen, verhandeln, kontrollieren).
- **Netzbildung** (Stück 5), **Zahlungsketten** (Stück 6); **PDF-Export** der Ergebnisse.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Die CI läuft mit Python 3.12; für die Streamlit Community Cloud ist die Python-Version im Dashboard einzustellen (3.12 empfohlen).

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
