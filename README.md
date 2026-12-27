# Wann sind zwei Bäume dieselbe Gestalt? Kanonform, Symmetrie und die Kosten der Prüfung – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-baum-isomorphie-demo.streamlit.app/)**

Interaktive Konzept-Demo zur **Baum-Isomorphie** (Gestalt eines Baums bis auf Umbenennung der Knoten), ein Stück der Linie „Bäume zählen“ von [Sebastian Hanisch](https://sebastianhanisch.net). Das Repository gehört zu `github.com/sebastianhanisch-net/baum-isomorphie-demo`, die App-Adresse ist `sebastianhanisch-baum-isomorphie-demo`. Die Demo baut aus zwei Bäumen die **Kanonform** (englisch canonical form) mit dem Zentrum als Wurzel, zählt die Gestalten (Otter-Formel gegen Aufzählung), misst den Anteil der Bäume mit einer Symmetrie in zwei Zählweisen und vergleicht die Schritte von AHU und Backtracking (Rückverfolgung) nach Familie, bis zu gebauten Härtefällen. Alle Daten sind erfunden; die Demo gibt keine Beratung. Anwendungsbeispiel: Zwei Leitungsnetze ohne Ring (erfundene Standorte) sollen als „gleich gebaut“ erkannt werden, auch wenn die Standorte anders benannt sind.

## Kernfrage und Kernbotschaft

**Wann sind zwei Bäume dieselbe Gestalt (isomorph), und was kostet die Prüfung?** Antwort in einem Absatz (gemessen; Zählweise der Zufallsbäume: gleichverteilt beschriftet über den Prüfer-Code):

Zwei Bäume sind dieselbe Gestalt, genau wenn ihre Kanonformen mit dem Zentrum als Wurzel gleich sind; wer die Wurzel am Knoten 0 aufhängt, erklärt in der gemessenen Reihe 263 von 300 isomorphen Zufallspaaren (n = 10; erwartet rund 257 ± 6) fälschlich für verschieden. AHU bleibt bei allen gemessenen Familien bei etwa 3 bis 4 Schritten je Knoten und Baum (nach der Zählregel unten); Backtracking mit Filter (B3) braucht bei Zufallsbäumen etwa so viele Schritte wie AHU oder weniger (Einheiten verschieden). Ohne Filter (B1, B2) brauchen isomorphe Zufallspaare mit n = 1024 ein Vielfaches; nicht isomorphe (gleiche Gradfolge) brauchen ohne Filter in jeder gemessenen Größe weniger Schritte als AHU und als B3. Der Filter spart also erst bei großen isomorphen Paaren; bis n = 64 braucht B3 auch bei isomorphen Paaren mehr Schritte als B1 und B2. Auf dem Pfad (nur B1), der Spinne (isomorph B1 und B2, nicht isomorph alle Stufen) und der gebauten Gabel braucht es ein Vielfaches; bei nicht isomorpher Spinne und bei der Gabel wird die Grenze von 200.000 (live, Raster) beziehungsweise 3.000.000 (eingefrorene Härtefälle) geprüften Kandidaten erreicht.

Was die Aussage **nicht** sagt: nichts über Wanduhrzeit (Schritte sind je Verfahren verschieden definiert), nichts über Tiefensuche oder „engstes Feld zuerst“ (nicht gebaut), nichts über unbeschriftet gleichgewichtete Zufallsbäume (nicht gemessen), nichts über Zufallsbäume anderer Art (rekursiv wachsende, Such- oder Galton–Watson-Bäume haben andere Formen).

## Modell

* **Baum und Gestalt:** zusammenhängend, n−1 Kanten, kreisfrei. Zwei Bäume sind **dieselbe Gestalt** (isomorph), wenn eine Umbenennung der Knoten die Kanten des einen auf die des anderen abbildet. Gezählt wird in zwei Zählweisen, die nie vermischt werden: **beschriftet** (jeder der n^(n−2) Bäume mit benannten Knoten einzeln, gleichverteilt) und **unbeschriftet** (jede Gestalt einmal, gleichgewichtet). Wurzelbäume kommen nur als Rechenschritt vor.
* **Zentrum und Kanonform:** Blätter schichtweise abschälen, bis ein Knoten oder zwei benachbarte übrig sind. Mit dem Zentrum als Wurzel ist die Form eines Knotens „(“, die sortierten Formen seiner Kinder, „)“; bei zwei Zentren stehen beide Hälften sortiert nebeneinander (getrennt durch „|“). Gleiche Form heißt gleiche Gestalt. |Aut| ist das Produkt der Fakultäten der Vielfachheiten gleicher Kinder-Teilbäume (bei zwei gleichen Hälften mal 2), die Gestalt hat n!/|Aut| beschriftete Bäume.
* **AHU** (Aho, Hopcroft, Ullman) in der Fassung mit Wörterbuch und Sortieren der Kind-Etiketten je Knoten, nicht die lineare Fassung mit Bucket- oder Radix-Sortierung. **Zählregel (ein AHU-Schritt):** Kantenzugriff beim Schälen + gelesenes Kind-Etikett + Vergleich beim Sortieren (eigene zählende Einfügesortierung, damit die Zahl nicht von der Python-Version abhängt) + Wörterbuchzugriff. Handwerte: Pfad aus fünf Knoten 14, Stern mit fünf Knoten 16, Pfad aus vier Knoten 8 Schritte je Baum.
* **Backtracking** (Breitensuche, chronologische Rückverfolgung) in drei fest gebauten Stufen: **B1** Grad und Eltern-Konsistenz (Wurzel von T1 ist Knoten 0), **B2** Wurzeln im Zentrum, **B3** B2 plus Filter auf Teilbaumgröße und -höhe. **Zählregel (ein Backtracking-Schritt):** ein geprüfter freier Kandidat plus die Vorprüfungen (Gradfolge: n; Schälen; Größe und Höhe: n je Wurzel); belegte Kandidaten werden übersprungen und nicht gezählt. Grenze: 200.000 geprüfte freie Kandidaten je Paar und Stufe (3.000.000 bei den Härtefällen der Tabelle). **Naives Probieren aller Umbenennungen** (n! Möglichkeiten, nur bis n = 8) ist eine dritte, eigene Einheit.
* **Familien der Paare:** Zufall (gleichverteilt beschriftet über den Prüfer-Code; „gleiche Gradfolge, nicht isomorph“ entsteht durch Mischen des Codes), Pfad, Stern, Raupe (Rückgrat n/3, Blätter zufällig verteilt) und Spinne (Beine (L+1, L+1, L, …, L) gegen (L+1, L+1, L+1, L−1, L, …, L) mit gleicher Knotenzahl, Gradfolge, Zentrum und Höhe). **Härtefälle:** **Gabel** (L = 3, n = 9k + 1: k Äste, bei einem liegt die Gabelung eine Stelle höher) und **Spinne** (L = 4, Beine wie oben).
* Der Prüfer-Decoder (Zufallsbäume) ist eine eigene Fassung und gegen Handwerte (H1: Code (3, 3, 4, 4) auf n = 6, 1.296 Bäume, 90 Codes zur Gestalt) geprüft, nicht gegen eine Quelldatei einer anderen Demo.
* Die Formeln stehen vollständig im 📐-Expander der App.

## Methodik

Zufall: ein exakt festgelegter SplitMix64 (`bim_rng.py`, Kopie der Vorlage, per Hash geprüft); jeder Zufalls-Seed einer Zelle entsteht aus Messreihe, Familie, Paartyp, n und dem Zufalls-Seed der Seitenleiste (nur Ganzzahlarithmetik, kein `hash()`). Die Zahl der Gestalten t(n) kommt auf drei unabhängigen Wegen: Aufzählung aller Wurzelbäume mit Zusammenfassen nach der Kanonform, Otter-Formel aus den Zahlen der Wurzelbäume (Euler-Transformation) und die Literaturliste (nur Gegenprobe). Die asymmetrischen Gestalten a(n) und damit die exakten Anteile mit Symmetrie kommen aus erzeugenden Funktionen mit ganzen Zahlen, unabhängig von der Aufzählung; exakt bis n = 100 (live bis n = 30, darüber eingefroren), die Stichprobe zieht gleichverteilt beschriftete Zufallsbäume. Teure Raster liegen eingefroren in `bim_tables.json` (Erzeuger `tools/bim_make_tables.py`, `--check` rechnet die kleinen Zellen neu); live gerechnet wird, was lokal in wenigen Sekunden fertig ist (Kosten bis n = 256 mit 10 bis 40 Paaren je Zelle, Härtefall mit Grenze 200.000). Entscheidungsregeln (Paarzahlen, Grenzen, Verwerfen zufällig isomorpher Paare, Messreihe 1 und 2 als Gegenprobe) stehen vor den Läufen im Kopf der Skripte.

## Befunde (gemessen, keine Behauptungen)

Jede Zahl steht in `tests/test_claims.py` nachgerechnet; die Tabellen stehen dort zeilenweise gegen `bim_tables.json`. Zähleinheit je Befund in der Zeile; Verhältnisse zwischen verschiedenen Schrittarten sind nur Größenordnungen.

| Frage | Befund (Voraussetzung) |
|---|---|
| Wie viele Gestalten gibt es? | t(10) = 106, t(12) = 551, t(14) = 3.159 freie Bäume: Aufzählung aller Wurzelbäume und Otter-Formel stimmen für n = 1 bis 14 überein; t(30) = 14.830.871.802 nach Otter (nicht aufgezählt). Die Zahlen t(n) für n ≤ 20 stimmen mit der Literaturliste OEIS A000055 (Lesestufe K) überein. Beschriftet sind es bei n = 10 genau 10^8 Bäume (Zählweise beschriftet). |
| Cayley-Summe | Für n = 2 bis 14 ergibt die Summe über alle Gestalten von n!/\|Aut\| genau n^(n−2) (Zähleinheit: beschriftete Bäume). |
| Bis wohin ist jeder Baum symmetrisch? | Von n = 2 bis n = 6 hat jede Gestalt eine Symmetrie (Anteil 1); die erste asymmetrische Gestalt hat n = 7 Knoten (a(7) = 1, a(8) = 1, a(10) = 6). |
| Anteil mit Symmetrie, beschriftet (jeder benannte Baum gleich wahrscheinlich) | n = 7: 0,700; n = 8: 0,846; n = 9: 0,772; n = 18: 0,829; n = 30: 0,928 (exakt). Er sinkt gegenüber dem Vorgänger nur bei n = 9, 11 und 13 (n = 7 bis 32). |
| Anteil mit Symmetrie, unbeschriftet (jede Gestalt gleich wichtig) | n = 7: 0,909; n = 8: 0,957; n = 9: 0,936; n = 18: 0,974 (exakt). Er sinkt nur bei n = 9 und 11 (n = 7 bis 32) und liegt in jedem n von 7 bis 32 über dem beschrifteten. Stichprobe beschriftet (20.000 Zufallsbäume): 0,8528 bei n = 20, 0,9670 bei n = 40, 0,9995 bei n = 100 (exakt 0,8505, 0,9662, 0,9997). |
| Die Falle Wurzel Knoten 0 | 263 von 300 isomorphen Zufallspaaren bei n = 10, 290 bei n = 50, 298 bei n = 200 erscheinen mit der Wurzel am Knoten 0 verschieden (erwartet rund 257 ± 6, 293 und 298; die Zahl streut um etwa ± 6); mit dem Zentrum als Wurzel 0 in jeder Zeile (Zufallsbäume, T2 umbenannt). |
| AHU-Schritte je Knoten | Zufallsbäume, isomorphe Paare: 3,4 Schritte je Knoten und Baum (3,38 bei n = 64, 3,44 bei n = 1024), bei allen Familien bei n = 1024 zwischen 3,0 (Pfad) und 4,0 (Stern). |
| Zufallsbäume, isomorph | Backtracking B1 und B2 kosten bis n = 128 weniger als AHU; bei n = 1024 braucht B1 im Mittel mindestens das 7-Fache, B2 mindestens das 15-Fache der AHU-Schritte (beide Messreihen, Summenverhältnis, Einheiten verschieden; bei 3 bis 4 von 40 Paaren (B1) und 12 bis 15 von 40 (B2) war die Grenze erreicht, die Mittel sind Untergrenzen). B3 braucht in jedem n von 8 bis 1024 und in beiden Reihen zwischen 0,9 und 1,1 mal so viele Schritte wie AHU (Mittel über 40 Paare). |
| Zufallsbäume, gleiche Gradfolge, nicht isomorph | B1, B2 und B3 brauchen in jedem n und in beiden Reihen weniger Schritte als AHU (Verhältnis 0,4 bis 0,8); keine Grenze erreicht. Die Zufallsbäume mit gleichem Grad sind meist früh unterscheidbar. |
| Pfad, Stern | Pfad (isomorph): B1 wächst rascher als AHU (n = 1024: mindestens das 20-Fache), B2 liegt bei 0,7 bis 0,8 der AHU-Schritte, B3 bei 1,0 bis 1,1 (n ≥ 16). Stern: B1 etwa ein Viertel, B2 die Hälfte, B3 drei Viertel der AHU-Schritte (n ≥ 64, beide Reihen, Abweichung unter 0,01). |
| Raupe | Isomorph: B1, B2, B3 bei etwa 0,4 bis 1,0 der AHU-Schritte (ab n = 64, beide Reihen, eine Ausnahme: B2 bei n = 256 in Reihe 2 mit einem Paar an der Grenze). Nicht isomorph: B1 bis B3 bei höchstens 0,25 der AHU-Schritte (n ≥ 64). |
| Spinne | Isomorph, ab n = 64: B1 und B2 brauchen mindestens das 25-Fache der AHU-Schritte (Untergrenzen, mit Paaren an der Grenze); B3 bleibt bei 0,9 bis 1,0. Nicht isomorph: ab n ≈ 256 erreichen alle drei Stufen bei allen 3 Paaren die Grenze (beide Reihen), AHU liegt bei etwa 1.500 (n ≈ 243) bis 6.100 (n ≈ 995). |
| Naives Probieren (n = 8) | Nicht isomorphe Paare: alle 8! = 40.320 Umbenennungen; isomorphe Zufallspaare im Mittel 13.881 (Reihe 1) und 10.673 (Reihe 2) geprüfte Permutationen, also etwa 10.000 bis 14.000 von 40.320 (je 5 Paare, Stichprobe klein, die Reihen weichen um 30 % ab: nur die Größenordnung zählt). |
| Gabel | k Äste, n = 9k + 1: Die vollständigen Zuordnungen der ersten Ebene sind unter B2 und B3 genau k! (k = 4 bis 9: 24 bis 362.880, solange die Grenze nicht erreicht ist); B2 braucht k = 4 bis 9 von 234 auf 2.801.054 Schritte, ab k = 10 erreichen alle drei Stufen die Grenze 3.000.000. AHU bleibt unter 750 Schritten (k ≤ 12, n ≤ 109), die Kopie von T1 kostet B3 höchstens 652. |
| Spinne (Härtefall) | k = 4 bis 12 Beine: B3 wächst von 98 (k = 4) auf 1.979.802 (k = 12), B1 und B2 erreichen die Grenze ab k = 10 bzw. 9; AHU bleibt unter 350 Schritten, die Kopie von T1 kostet B3 höchstens 316. |

Kosten je Paar, Mittel über 40 Paare (Zufall) bzw. 10 und 6 (Spinne, nicht isomorph 6 bis n ≈ 64, danach 3), Messreihe 1 (die Messreihe 2 mit anderen Zufalls-Seeds liegt in `bim_tables.json` und im Expander der App; die Aussagen oben gelten in beiden), „≥“: bei mindestens einem Paar war die Grenze erreicht, das Mittel ist eine Untergrenze:

**Zufall, isomorph**

| Knoten | AHU | B1 | B2 | B3 |
|---|---|---|---|---|
| 16 | 101 | 48 | 66 | 102 |
| 64 | 433 | 224 | 399 | 407 |
| 256 | 1.749 | 1.494 | 4.767 | 1.635 |
| 1024 | 7.045 | ≥ 58.340 | ≥ 116.454 | 6.539 |

**Zufall, gleiche Gradfolge, nicht isomorph**

| Knoten | AHU | B1 | B2 | B3 |
|---|---|---|---|---|
| 16 | 102 | 50 | 48 | 65 |
| 64 | 430 | 191 | 191 | 276 |
| 256 | 1.751 | 736 | 767 | 1.137 |
| 1024 | 7.023 | 2.930 | 3.070 | 4.145 |

**Pfad, isomorph**

| Knoten | AHU | B1 | B2 | B3 |
|---|---|---|---|---|
| 16 | 88 | 73 | 69 | 93 |
| 64 | 376 | 654 | 289 | 381 |
| 256 | 1.528 | 11.373 | 1.146 | 1.532 |
| 1024 | 6.136 | ≥ 143.823 | 4.398 | 6.140 |

**Spinne, isomorph**

| Knoten (tatsächlich) | AHU | B1 | B2 | B3 |
|---|---|---|---|---|
| 13 | 87 | 67 | 191 | 79 |
| 59 | 375 | 43.401 | ≥ 119.655 | 355 |
| 243 | 1.514 | ≥ 200.244 | ≥ 200.728 | 1.466 |
| 995 | 6.088 | ≥ 181.483 | ≥ 183.468 | 5.981 |

**Spinne, gleiche Gradfolge, nicht isomorph**

| Knoten (tatsächlich) | AHU | B1 | B2 | B3 |
|---|---|---|---|---|
| 13 | 87 | 117 | 167 | 91 |
| 59 | 379 | ≥ 200.060 | ≥ 200.176 | 1.333 |
| 243 | 1.522 | ≥ 200.244 | ≥ 200.728 | ≥ 201.214 |
| 995 | 6.127 | ≥ 200.996 | ≥ 202.984 | ≥ 204.974 |

**Härtefall Gabel** (Grenze 3.000.000; ein festes Paar je k, B1 hängt von der Nummerierung ab)

| k | Knoten | AHU | B1 | B2 | B3 | B3 auf Kopie |
|---|---|---|---|---|---|---|
| 4 | 37 | 234 | 389 | 234 | 308 | 220 |
| 5 | 46 | 291 | 1.306 | 822 | 914 | 274 |
| 6 | 55 | 348 | 7.173 | 4.640 | 4.750 | 328 |
| 7 | 64 | 410 | 54.091 | 34.050 | 34.178 | 382 |
| 8 | 73 | 470 | 474.514 | 291.258 | 291.404 | 436 |
| 9 | 82 | 528 | ≥ 3.000.083 | 2.801.054 | 2.801.218 | 490 |
| 10 | 91 | 586 | ≥ 3.000.092 | ≥ 3.000.272 | ≥ 3.000.454 | 544 |
| 11 | 100 | 638 | ≥ 3.000.101 | ≥ 3.000.299 | ≥ 3.000.499 | 598 |
| 12 | 109 | 705 | ≥ 3.000.110 | ≥ 3.000.326 | ≥ 3.000.544 | 652 |

**Härtefall Spinne** (L = 4)

| k | Knoten | AHU | B1 | B2 | B3 | B3 auf Kopie |
|---|---|---|---|---|---|---|
| 4 | 19 | 118 | 53 | 276 | 98 | 114 |
| 5 | 23 | 149 | 342 | 1.353 | 132 | 138 |
| 6 | 27 | 183 | 4.273 | 8.876 | 158 | 161 |
| 7 | 31 | 204 | 56.647 | 69.231 | 350 | 184 |
| 8 | 35 | 243 | 276.701 | 613.704 | 498 | 216 |
| 9 | 39 | 272 | 1.840.965 | ≥ 3.000.116 | 6.383 | 236 |
| 10 | 43 | 288 | ≥ 3.000.044 | ≥ 3.000.128 | 32.468 | 264 |
| 11 | 47 | 334 | ≥ 3.000.048 | ≥ 3.000.140 | 154.413 | 288 |
| 12 | 51 | 344 | ≥ 3.000.052 | ≥ 3.000.152 | 1.979.802 | 316 |

## Befunde und Korrekturen gegenüber dem Plan

Die Zahlen des Plans stammten von einer belasteten Maschine und sind Erwartungen; alle Zahlen oben sind neu gemessen.

* **Wurzel-Falle:** Der Plan nannte 254, 293 und 299 von 300 (n = 10, 50, 200); neu gemessen (anderer Zufalls-Seed) sind es 263, 290 und 298. Die Aussage ist dieselbe; „Wurzel Knoten 0 trennt isomorphe Paare“ heißt im Text jetzt „erklärt isomorphe Paare fälschlich für verschieden“.
* **AHU-Schritte je Knoten:** Plan etwa 3,5, gemessen 3,4 (n ≥ 64) mit der eigenen zählenden Einfügesortierung („3,4 nach dieser Zählregel“, nicht nach der Sortierung von CPython).
* **Zufallsbäume n = 1024, B1 und B2:** Das Mittel ist zensiert (Paare an der Grenze 200.000), die App zeigt „≥“, den Median daneben und die Zahl der Paare an der Grenze. Mediane: B1 das 3,3- bis 3,5-Fache, B2 das 12,3- bis 15,6-Fache des AHU-Medians (Reihe 2 bzw. 1); der Plan nannte 3,2 und 14,7. Mittel (Summenverhältnis): B1 mindestens 8,3 und 8,0, B2 mindestens 16,5 und 15,8; der Plan 8,9 und 16,4 als Untergrenzen.
* **Exakter Anteil mit Symmetrie bis n = 100 statt nur n ≤ 18** (Messlücke des Plans geschlossen): erzeugende Funktionen mit ganzen Zahlen, Stichprobe nur als Gegenprobe.
* **Der Anteil sinkt bei beiden Zählweisen nicht gleichmäßig:** beschriftet bei n = 9, 11, 13, unbeschriftet bei n = 9 und 11; von n = 14 an steigen beide bis n = 32 (geprüft bis dort). Das Verdikt der App nennt beide Zählweisen.
* **Regler:** Die Zählweise ist kein Regler (beide Zählweisen stehen immer nebeneinander, unbeschriftet nur exakt); die Stufen B1 bis B3 sind kein Regler (alle drei stehen immer in der Tabelle); die Wurzelwahl ist eine Auswahl („Zentrum“, „Knoten 0“, „Knoten 3“, „Blatt mit kleinster Nummer“) statt eines Reglers „gewählt“; die Reihenfolge der Abschnitte ist: Kanonform-Werkstatt zuerst (Ergebnis), dann Zählen, Symmetrie, Kosten, Härtefall.
* **Spinne als Paarfamilie:** Für n < 16 gibt es keine Spinne (die kürzeren Beine hätten Länge 0); die Auswahl „Spinne“ meldet das dort und rechnet nicht.
* **Härtefälle k = 4 bis 12** für beide Typen (der Plan nennt den Regler k = 2 bis 9); B2 und B3 haben bei der Gabel genau k! vollständige Zuordnungen der ersten Ebene (Test), B1 hängt wegen der Wurzel Knoten 0 von der Nummerierung ab und folgt keiner Formel.
* **Aus der Tabelle ergänzt:** Die Gegenprobe mit zweiter Messreihe, die „≥“-Kennzeichnung und die Mediane stehen in der App im Expander „Gegenprobe“.

## Ehrliche Grenzen

* Zählweise der Zufallsbäume: gleichverteilt beschriftet (Prüfer-Code). Für gleichgewichtet unbeschriftete Bäume gibt es nur die exakten Anteile, keine Kostenmessung; rekursiv wachsende Bäume, Suchbäume aus Zufallsfolgen und Galton–Watson-Bäume haben andere Formen (zum Beispiel andere Höhen) und sind nicht gemessen.
* Backtracking ist nur als Breitensuche mit chronologischer Rückverfolgung gemessen, in drei Stufen; Tiefensuche, „engstes Feld zuerst“ und weitere Filter (Farbverfeinerung) sind nicht gemessen. Die Härtefälle Gabel und Spinne sind für diese Stufen gebaut und sagen nichts über Zufallsbäume.
* Schritte sind keine Sekunden. AHU-Schritte, Backtracking-Schritte und Permutationen sind verschiedene Einheiten; Verhältnisse gelten nur als Größenordnung. Die Zeit wurde nicht gemessen.
* Die AHU-Fassung hier sortiert mit Vergleichen; die „lineare Zeit“ der Literatur braucht Bucket- oder Radix-Sortierung und ist hier nicht umgesetzt.
* Mittel mit Paaren an der Grenze sind Untergrenzen („≥“), nicht Messwerte; wo mehr als die Hälfte der Paare die Grenze erreicht, gilt das auch für den Median.
* Paarzahlen sind klein (3 bis 40 Paare je Zelle, 5 für das Permutieren); jede Aussage über das Raster gilt nur, wenn sie in beiden Messreihen gilt.
* Literatur nur als Zusammenfassung gelesen (Aho, Hopcroft, Ullman 1974; Otter 1948; Prüfer 1918; Cayley 1889; OEIS A000055, A000081, A000220), nicht die Originale. „Im Portfolio kein Treffer“ ist keine Neuheitsaussage.

## Verifikation

Die Suite hat **236 Tests**.

- **Kern:** Handbeispiele von Hand gerechnet (Prüfer-Code H1, Kanonform von B7 und Pfad aus vier Knoten, H6 die sechs Bäume mit 6 Knoten mit \|Aut\| 2, 2, 2, 6, 8, 120, H8 AHU-Schritte, H10 k! Zuordnungen der Gabel) in `tests/conftest.py`, `tests/test_trees.py`, `tests/test_algorithm.py`.
- **Orakel:** `tests/test_oracle_baum_isomorphie.py`: eigenes Probieren aller Umbenennungen (n ≤ 8), Gruppieren aller beschrifteten Bäume nach der kleinsten Kantenmenge (n ≤ 6), networkx (`is_isomorphic`, `nonisomorphic_trees`; importorskip), absichtlich eingebaute Fehler (Wurzel am Knoten 0, Kanonform ohne Sortieren) werden gefunden.
- **Zählen:** `tests/test_zaehlen.py`: Otter gegen Aufzählung (n ≤ 14) und Literaturliste (n ≤ 20), asymmetrische Gestalten aus erzeugenden Funktionen gegen Aufzählung und Literatur, Cayley-Summe, Mittel von 1/|Aut|, Anteile exakt.
- **Verdikte** an gesetzten und gemessenen Werten (`tests/test_verdicts.py`), **Presets** (jedes zeigt, was sein Name sagt; eines ohne Effekt), **Layout** (Schnellstart oben, aktives Preset hervorgehoben, jede Regleränderung hebt es auf), **AppTest** (jeder Button, jeder Regler an den Rändern, jede Auswahl), Randfälle, Footer, Laufzeit-Importe, Zufallsquelle per Hash, Tabellenerzeuger `--check`, `modul_frisch`.
- **Behauptungen:** `tests/test_claims.py` rechnet jede Zahl der README nach und prüft die Tabellenzeilen gegen `bim_tables.json`.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App |
| `modul_frisch.py` | lädt Hilfsmodule nach einem Update neu |
| `bim_algorithm.py` | Kanonform, AHU mit Schrittzählung, Backtracking B1 bis B3, Permutieren, \|Aut\| |
| `bim_constants.py` | Regler-Grenzen, feste Annahmen, Literaturlisten, Farben, Presets |
| `bim_evaluation.py` | Kennzahlen je Abschnitt und die Verdikte |
| `bim_layout.py` | Fester Kopf (Stylesheet) |
| `bim_messung.py` | Paar-Familien, Kostenzellen, Härtefälle, Wurzel-Falle, Stichprobe der Symmetrie |
| `bim_presets.py` | Permalink, Presets (Schnellstart in der Seitenleiste), Zufalls-Seed-Button |
| `bim_rng.py` | SplitMix64 (Kopie der Vorlage) |
| `bim_tabellen.py` | liest `bim_tables.json` |
| `bim_trees.py` | Bäume als Nachbarlisten: Prüfer-Decoder, Familien, Zentrum |
| `bim_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `bim_zaehlen.py` | Aufzählung, Otter, asymmetrische Gestalten, Anteile |
| `bim_tables.json` | eingefrorene Messtabellen |
| `tools/bim_make_tables.py` | Erzeuger der Tabellen (`--check`) |
| `requirements-dev.txt` | Laufzeit plus pytest, networkx |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `tests/` | Tests wie oben |

## Bewusst nicht umgesetzt

Tiefensuche und „engstes Feld zuerst“ für das Backtracking, Farbverfeinerung als Filter, die lineare AHU-Fassung mit Bucket-Sortierung, Isomorphie allgemeiner Graphen, Wanduhr- und Speichermessungen, Zufallsbäume anderer Art (rekursiv, Suchbaum, Galton–Watson), Kostenmessung für gleichgewichtet unbeschriftete Zufallsbäume.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
