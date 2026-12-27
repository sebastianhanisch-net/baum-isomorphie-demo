"""Konstanten: Regler-Grenzen, feste Annahmen, Literaturlisten, Messreihen und Presets.

Zählweisen (nie vermischt): (i) beschriftet gleichverteilt = jeder der n^(n-2) Bäume mit benannten Knoten gleich wahrscheinlich;
(ii) unbeschriftet gleichgewichtet = jede Gestalt (Isomorphieklasse) gleich wichtig; (iii) Wurzelbäume (nur Verweis)."""

SEED_MAX, DEFAULT_SEED = 999999, 35

# --- Experiment 2: Zählen --------------------------------------------------------------------------------------------------------------
N_ZAEHL_MIN, N_ZAEHL_MAX, DEFAULT_N_ZAEHL = 2, 30, 10      # Otter bis 30 (Aufzählung nur bis N_ENUM_LIVE live)
N_ENUM_LIVE = 12                                           # Aufzählung aller Gestalten live bis hier (4.766 Wurzelbäume mit 12 Knoten)
N_ENUM_FROZEN = 14                                         # eingefrorene Aufzählung bis hier (tools/bim_make_tables.py)

# --- Experiment 3: Symmetrie -----------------------------------------------------------------------------------------------------------
N_SYMM_MIN, N_SYMM_MAX, DEFAULT_N_SYMM = 2, 100, 18
N_EXAKT_LIVE = 30                                          # exakt (erzeugende Funktionen) live bis hier, darüber aus der eingefrorenen Tabelle (bis N_SYMM_MAX)
STICHPROBE_BAEUME = 1000                                   # Bäume je Stichprobe live (O(n) je Baum)
STICHPROBE_TABELLE = {20: 20000, 25: 20000, 40: 20000, 60: 20000, 100: 20000, 300: 5000}   # Bäume je Zeile der eingefrorenen Tabelle

# --- Experiment 1 (Ergebnis): Kanonform-Werkstatt --------------------------------------------------------------------------------------
BEISPIELE = (
    "B7 und eine umbenannte Kopie",
    "Gleiche Gradfolge, nicht isomorph",
    "Zwei Zentren: Pfad aus vier Knoten",
    "Zufallsbaum (n = 12) und eine umbenannte Kopie",
    "Zufallsbaum (n = 12) und ein anderer mit gleicher Gradfolge",
)
WURZELN = ("Zentrum", "Knoten 0", "Knoten 3", "ein Blatt (kleinste Nummer)")
N_ZUFALLSBAUM = 12
FALLE_N = (10, 50, 200)                                    # Bäume je Zeile der Wurzel-Falle (live)
FALLE_PAARE = 300

# --- Experiment 4: Kosten --------------------------------------------------------------------------------------------------------------
FAMILIEN = ("Zufall", "Pfad", "Stern", "Raupe", "Spinne")
PAARTYPEN = ("isomorph", "gleiche Gradfolge, nicht isomorph")
N_KOSTEN_OPTIONEN = (8, 16, 32, 64, 128, 256, 1024)
DEFAULT_N_KOSTEN = 64
N_KOSTEN_LIVE_MAX = 256                                    # darüber nur die eingefrorene Tabelle
PAARE_FAMILIE = {"Zufall": 20, "Pfad": 10, "Stern": 10, "Raupe": 20, "Spinne": 10}                 # Paare je Zelle live
PAARE_TABELLE = {"Zufall": 40, "Pfad": 10, "Stern": 10, "Raupe": 40, "Spinne": 10}                 # Paare je Zelle der Tabelle
PAARE_SPINNE_NICHT_ISOMORPH = {"live": 4, "tabelle_klein": 6, "tabelle_gross": 3}                  # Spinne, nicht isomorph (teuer)
SPINNE_LIVE_MAX_N = 64                                     # Spinne darüber: nur eingefroren (200.000-Grenzläufe)
GRENZE_FREI = 200_000                                      # höchstens so viele geprüfte freie Kandidaten je Paar und Stufe
PERMUTIEREN_MAX_N = 8                                      # naives Probieren aller Umbenennungen nur bis hier (n! Möglichkeiten)
PERMUTIEREN_PAARE = 5

# --- Experiment 5: Härtefall -----------------------------------------------------------------------------------------------------------
TYPEN_HAERTE = ("Gabel", "Spinne")
K_MIN, K_MAX, DEFAULT_K = 4, 12, 7
GRENZE_HAERTE_LIVE = 200_000
GRENZE_HAERTE_TABELLE = 3_000_000
GABEL_L = 3                                                # Gabel: n = 3 L k + 1 Knoten (L = 3: 9k + 1)
SPINNE_L = 4                                               # Spinne: Beinlänge L (Beine L+1, L-1)

# --- Messreihen (Zufalls-Seeds vorab festgelegt, nichts wird auf Zufalls-Seeds abgestimmt) ----------------------------------------------
REIHE_APP = 100392            # Anzeige in der App (der Zufalls-Seed der Seitenleiste wird eingemischt)
REIHE_TABELLEN = 200392       # eingefrorene Tabellen, Messreihe 1
REIHE_GEGENPROBE = 300392     # eingefrorene Tabellen, Messreihe 2 (anderer Zufalls-Seed, gleiche Zellen)
Z_SCHWELLE = 3.0

# --- Literatur (Lesestufe K, Kurzfassung der Seite gelesen; nur als Gegenprobe, nie als eigene Messung) -------------------------------
# OEIS A000055: Zahl der freien Bäume t(n), n = 1..20; OEIS A000220: Zahl der asymmetrischen freien Bäume a(n), n = 1..20 (QUELLEN.md 1.2, 1.3).
T_LIT = (1, 1, 1, 2, 3, 6, 11, 23, 47, 106, 235, 551, 1301, 3159, 7741, 19320, 48629, 123867, 317955, 823065)
A_LIT = (1, 0, 0, 0, 0, 0, 1, 1, 3, 6, 15, 29, 67, 139, 310, 667, 1480, 3244, 7241, 16104)
T30_LIT = 14830871802         # t(30), OEIS A000055
R_LIT = (1, 1, 2, 4, 9, 20, 48, 115, 286, 719, 1842, 4766, 12486, 32973)    # OEIS A000081: gewurzelte Bäume r(n), n = 1..14

COLOR_ZENTRUM = "#2F6B65"
COLOR_KNOTEN = "#4c78a8"
COLOR_WURZEL = "#e8833a"
COLOR_B1, COLOR_B2, COLOR_B3, COLOR_AHU = "#b04a4a", "#c8872b", "#7a6aa8", "#2F6B65"

DEFAULTS = {
    "beispiel": BEISPIELE[0], "wurzel": WURZELN[0], "seed": DEFAULT_SEED, "n_zaehl": DEFAULT_N_ZAEHL, "n_symm": DEFAULT_N_SYMM,
    "familie": "Zufall", "paartyp": PAARTYPEN[0], "n_kosten": DEFAULT_N_KOSTEN, "typ": "Gabel", "k": DEFAULT_K,
}


def _preset(**aenderung):
    return {**DEFAULTS, **aenderung}


PRESETS = {
    "Standardfall: B7 und die umbenannte Kopie": _preset(),
    "Falle: Wurzel Knoten 0": _preset(beispiel=BEISPIELE[3], wurzel="Knoten 0"),
    "Gleiche Gradfolge, nicht isomorph": _preset(beispiel=BEISPIELE[1]),
    "Zwei Zentren (Pfad aus vier Knoten)": _preset(beispiel=BEISPIELE[2], wurzel="Knoten 0"),
    "Gestalten zählen: n = 12": _preset(n_zaehl=12),
    "Symmetrie: n = 9 gegen n = 8": _preset(n_symm=9),
    "Ohne Effekt: n = 6, jeder Baum symmetrisch": _preset(n_symm=6, n_zaehl=6),
    "Zufallsbäume n = 256, isomorph": _preset(n_kosten=256),
    "Härtefall Gabel k = 10": _preset(typ="Gabel", k=10),
    "Härtefall Spinne k = 9": _preset(typ="Spinne", k=9),
}
PRESET_HELP = {
    "Standardfall: B7 und die umbenannte Kopie": "Ein erfundener Baum mit sieben Knoten und eine Kopie mit anderen Knotennamen; Wurzel im Zentrum: gleiche Kanonform, also dieselbe Gestalt.",
    "Falle: Wurzel Knoten 0": "Ein Zufallsbaum mit zwölf Knoten und seine umbenannte Kopie, beide am Knoten 0 aufgehängt: die Formen weichen meist ab, obwohl es dieselbe Gestalt ist.",
    "Gleiche Gradfolge, nicht isomorph": "Zwei Bäume mit sieben Knoten und denselben Graden, aber verschiedener Gestalt: die Kanonformen sind verschieden.",
    "Zwei Zentren (Pfad aus vier Knoten)": "Der Pfad hat zwei Zentren; die zweite Fassung ist anders benannt. Mit Wurzel Knoten 0 kommen verschiedene Formen heraus, mit dem Zentrum gleiche.",
    "Gestalten zählen: n = 12": "Zählt die freien Bäume mit zwölf Knoten: 551 Gestalten (Otter-Formel und Aufzählung aller Wurzelbäume), dagegen 12^10 beschriftete Bäume.",
    "Symmetrie: n = 9 gegen n = 8": "Anteil der Bäume mit einer Symmetrie bei n = 9, daneben n = 8: der Anteil steigt nicht gleichmäßig mit n.",
    "Ohne Effekt: n = 6, jeder Baum symmetrisch": "Von n = 2 bis n = 6 hat jeder Baum eine Symmetrie (Anteil 1,000): „fast alle“ sagt hier nichts. Zählen mit n = 6 zeigt die sechs Gestalten.",
    "Zufallsbäume n = 256, isomorph": "Zufallsbäume mit rund 256 Knoten, zweiter Baum eine umbenannte Kopie: Backtracking mit Größen- und Höhenfilter braucht Schritte in derselben Größenordnung wie AHU.",
    "Härtefall Gabel k = 10": "Zehn vertauschbare Äste, die sich erst tief unterscheiden: Backtracking erreicht die Grenze von 200.000 geprüften Kandidaten, AHU braucht unter tausend Schritte.",
    "Härtefall Spinne k = 9": "Neun Beine, ein Paar mit gleicher Gradfolge, gleichem Zentrum und gleicher Höhe: auch der Größen- und Höhenfilter wächst stark mit k.",
}
