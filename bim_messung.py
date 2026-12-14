"""Messungen der Kosten: Paar-Familien, Kostenzellen, Härtefälle (Gabel, Spinne) und die Wurzel-Falle.

Entscheidungsregeln, vor den Läufen festgelegt (nichts davon wurde nach Ansicht von Messwerten verändert):
* Jede Zelle (Familie, Paartyp, n) zieht ihre Paare aus einem eigenen Zufallsstrom, dessen Zufalls-Seed nur aus Messreihe, Familie, Paartyp, n und dem Zufalls-Seed
  der Seitenleiste gebildet wird (kein hash()). Zwei Messreihen (Gegenprobe) haben verschiedene Zufalls-Seeds und gleiche Zellen.
* Zufall, Paartyp „gleiche Gradfolge, nicht isomorph“: der Prüfer-Code des ersten Baums wird gemischt; Paare, die dabei doch isomorph herauskommen, zählen nicht
  (AHU entscheidet) und werden nur gezählt (`verworfen`).
* Pfad und Stern haben keine zweite Gestalt mit gleicher Gradfolge; Spinne braucht n >= 16 (Beine der Länge L-1 >= 1).
* Grenze: höchstens `grenze` geprüfte freie Kandidaten je Paar und Stufe. Wird sie erreicht, ist der Wert eine Untergrenze („mindestens“), das Mittel zensiert;
  der Median bleibt aussagekräftig, solange weniger als die Hälfte der Paare die Grenze erreichen.
* Verhältnisse (Summe Backtracking-Schritte / Summe AHU-Schritte) gelten nur als Größenordnung: Die Schrittarten sind verschiedene Zähleinheiten (siehe bim_algorithm)."""

import statistics

from bim_algorithm import STUFEN, ahu_paar, bt_paar, neuer_zaehler, permutieren, Register, ahu_schluessel, wurzel_etikett
from bim_constants import (
    FAMILIEN,
    GABEL_L,
    GRENZE_FREI,
    PAARE_SPINNE_NICHT_ISOMORPH,
    PAARTYPEN,
    PERMUTIEREN_MAX_N,
    PERMUTIEREN_PAARE,
    SPINNE_L,
)
from bim_rng import SplitMix64
from bim_trees import (
    adj_aus_kanten,
    gabel,
    pfad,
    pruefer_decode,
    raupe,
    spinne,
    spinne_beine_t1,
    spinne_beine_t2,
    stern,
    umbenennen,
    zufallscode,
)

SPINNE_MIN_N = 16


def zellen_seed(reihe, familie, paartyp, n, nutzer_seed=0):
    """Zufalls-Seed einer Zelle aus Messreihe, Familie, Paartyp, n und dem Zufalls-Seed der Seitenleiste (nur Ganzzahlarithmetik)."""
    return (reihe * 1_000_003 + FAMILIEN.index(familie) * 100_003 + PAARTYPEN.index(paartyp) * 10_007 + n * 101 + nutzer_seed * 7919) & ((1 << 63) - 1)


def spinne_parameter(n):
    """Zahl der Beine k und Grundlänge L einer Spinne mit etwa n Knoten (die tatsächliche Knotenzahl ist 1 + (k+1) L + 2 (L+1) - L ... siehe `spinne_beine_t1`)."""
    k = max(5, round(n ** 0.5))
    return k, (n - 3) // k


def paar(familie, n, iso, rng):
    """Ein Paar (T1, T2) der Familie, beide mit zufälligen Knotennamen. iso: T2 ist eine umbenannte Kopie; sonst gleiche Gradfolge, andere Gestalt (soweit es sie gibt)."""
    if familie == "Zufall":
        code = zufallscode(rng, n)
        a1 = adj_aus_kanten(n, pruefer_decode(code, n))
        if iso:
            a2 = a1
        else:
            c2 = list(code)
            rng.shuffle(c2)
            a2 = adj_aus_kanten(n, pruefer_decode(c2, n))
    elif familie == "Pfad":
        a1 = a2 = pfad(n)
    elif familie == "Stern":
        a1 = a2 = stern(n)
    elif familie == "Raupe":
        s = max(3, n // 3)
        lc = [0] * s
        for _ in range(n - s):
            lc[rng.below(s)] += 1
        a1 = raupe(s, lc)
        if iso:
            a2 = a1
        else:
            l2 = list(lc)
            rng.shuffle(l2)
            a2 = raupe(s, l2)
    elif familie == "Spinne":
        k, L = spinne_parameter(n)
        a1 = spinne(spinne_beine_t1(k, L))
        a2 = a1 if iso else spinne(spinne_beine_t2(k, L))
    else:
        raise ValueError(f"unbekannte Familie {familie}")
    return umbenennen(a1, rng), umbenennen(a2, rng)


def hat_zweite_gestalt(familie):
    return familie not in ("Pfad", "Stern")


def paare_je_zelle(familie, paartyp, n, tabelle):
    """Zahl der Paare je Zelle (Tabelle: größere Reihen als live; teure nicht isomorphe Spinne wenige Paare)."""
    from bim_constants import PAARE_FAMILIE, PAARE_TABELLE

    if familie == "Spinne" and paartyp != PAARTYPEN[0]:
        w = PAARE_SPINNE_NICHT_ISOMORPH
        return (w["tabelle_klein"] if n <= 64 else w["tabelle_gross"]) if tabelle else w["live"]
    return (PAARE_TABELLE if tabelle else PAARE_FAMILIE)[familie]


def kosten_zelle(familie, paartyp, n, paare, seed, grenze=GRENZE_FREI, mit_permutation=False):
    """Misst `paare` Paare. Rückgabe: {"n_ist", "paare" (behalten), "verworfen", "ahu": [..], "B1": [..], "B2": [..], "B3": [..], "cap": {Stufe: Zahl},
    "scan_B1": [..], "perm": [..] oder None, "ergebnis_falsch": 0}. Jede Stufe wird gegen AHU geprüft (Abweichung steigert `ergebnis_falsch`; muss 0 bleiben)."""
    iso = paartyp == PAARTYPEN[0]
    rng = SplitMix64(seed)
    z = {"n_ist": 0, "paare": 0, "verworfen": 0, "ahu": [], "cap": {s: 0 for s in STUFEN}, "scan_B1": [], "perm": [] if mit_permutation else None, "ergebnis_falsch": 0}
    for s in STUFEN:
        z[s] = []
    for _ in range(paare):
        a1, a2 = paar(familie, n, iso, rng)
        z["n_ist"] = len(a1)
        ra, sa, _ = ahu_paar(a1, a2)
        if not iso and ra:
            z["verworfen"] += 1
            continue
        z["paare"] += 1
        z["ahu"].append(sa)
        for s in STUFEN:
            rb, sb, zz = bt_paar(a1, a2, s, grenze)
            if rb is None:
                z["cap"][s] += 1
            elif rb != ra:
                z["ergebnis_falsch"] += 1
            z[s].append(sb)
            if s == "B1":
                z["scan_B1"].append(zz["scan"])
        if mit_permutation and len(z["perm"]) < PERMUTIEREN_PAARE and len(a1) <= PERMUTIEREN_MAX_N:
            rp, versuche = permutieren(a1, a2, PERMUTIEREN_MAX_N)
            if rp != ra:
                z["ergebnis_falsch"] += 1
            z["perm"].append(versuche)
    return z


def zusammenfassung(z):
    """Kennzahlen einer Zelle: je Verfahren Summe, Mittel (zensiert!), Median, Maximum, Zahl der Paare an der Grenze, und die Summenverhältnisse zu AHU."""
    out = {"n_ist": z["n_ist"], "paare": z["paare"], "verworfen": z["verworfen"], "ergebnis_falsch": z["ergebnis_falsch"]}
    if not z["paare"]:
        return out
    sa = sum(z["ahu"])
    out["ahu"] = {"summe": sa, "mittel": sa / z["paare"], "median": statistics.median(z["ahu"]), "max": max(z["ahu"])}
    for s in STUFEN:
        xs = z[s]
        out[s] = {"summe": sum(xs), "mittel": sum(xs) / len(xs), "median": statistics.median(xs), "max": max(xs), "grenze": z["cap"][s], "verhaeltnis": sum(xs) / sa}
    out["scan_B1_mittel"] = sum(z["scan_B1"]) / len(z["scan_B1"])
    if z["perm"]:
        out["perm"] = {"mittel": sum(z["perm"]) / len(z["perm"]), "paare": len(z["perm"])}
    return out


# ------------------------------------------------------------------------------------------------------------------------------------- Härtefall
def haerte_paar(typ, k):
    """Das gebaute Paar des Härtefalls (ohne Umbenennung): Gabel (L = 3, n = 9k + 1) oder Spinne (L = 4)."""
    if typ == "Gabel":
        return gabel(k, GABEL_L, False), gabel(k, GABEL_L, True)
    if typ == "Spinne":
        return spinne(spinne_beine_t1(k, SPINNE_L)), spinne(spinne_beine_t2(k, SPINNE_L))
    raise ValueError(typ)


def haertefall(typ, k, grenze, seed):
    """Ein Härtefall-Paar (beide Bäume zufällig umbenannt): AHU, B1, B2, B3 (Schritte, Ergebnis, vollständige Ebene-1-Zuordnungen) und, zur Gegenprobe, die Kopie von T1."""
    rng = SplitMix64(seed)
    b1, b2 = haerte_paar(typ, k)
    a1, a2 = umbenennen(b1, rng), umbenennen(b2, rng)
    ra, sa, _ = ahu_paar(a1, a2)
    z = {"typ": typ, "k": k, "n": len(a1), "ahu": sa, "ahu_iso": ra, "stufen": {}}
    for s in STUFEN:
        rb, sb, zz = bt_paar(a1, a2, s, grenze)
        z["stufen"][s] = {"schritte": sb, "ergebnis": rb, "ebene1": zz["ebene1"]}
    kopie = umbenennen(b1, rng)
    for s in ("B1", "B3"):
        rb, sb, _ = bt_paar(a1, kopie, s, grenze)
        z["stufen"][s]["kopie"] = sb
        z["stufen"][s]["kopie_ergebnis"] = rb
    return z


def haerte_seed(typ, k):
    """Fester Zufalls-Seed des Härtefalls (unabhängig vom Zufalls-Seed der Seitenleiste: live und eingefroren messen dasselbe Paar)."""
    from bim_constants import REIHE_TABELLEN, TYPEN_HAERTE

    return REIHE_TABELLEN * 1000 + TYPEN_HAERTE.index(typ) * 100 + k


def symmetrie_stichprobe(n, baeume, seed):
    """Anteil der beschrifteten Bäume mit nichttrivialem Automorphismus in einer Stichprobe gleichverteilter beschrifteter Bäume (Prüfer-Code).
    Rückgabe (Zahl mit Symmetrie, Zahl der Bäume)."""
    from bim_algorithm import hat_symmetrie
    from bim_trees import zufallsbaum

    rng = SplitMix64(seed)
    mit = 0
    for _ in range(baeume):
        _, adj = zufallsbaum(rng, n)
        mit += int(hat_symmetrie(adj))
    return mit, baeume


# ----------------------------------------------------------------------------------------------------------------------------------- Wurzel-Falle
def wurzel_falle(n, paare, seed):
    """Isomorphe Zufallspaare (T2 umbenannt): wie oft kommen verschiedene Kanonformen heraus, wenn man am Knoten 0 aufhängt, und wie oft am Zentrum?"""
    rng = SplitMix64(seed)
    falsch0 = falsch_z = 0
    for _ in range(paare):
        code = zufallscode(rng, n)
        a1 = adj_aus_kanten(n, pruefer_decode(code, n))
        a2 = umbenennen(a1, rng)
        reg = Register()
        zz = neuer_zaehler()
        if wurzel_etikett(a1, 0, -1, reg, zz) != wurzel_etikett(a2, 0, -1, reg, zz):
            falsch0 += 1
        if ahu_schluessel(a1, reg, zz) != ahu_schluessel(a2, reg, zz):
            falsch_z += 1
    return {"n": n, "paare": paare, "falsch_knoten0": falsch0, "falsch_zentrum": falsch_z}
