"""Auswertung: Kennzahlen je Abschnitt der App und die Verdikte (reine Funktionen `verdict_*(...) -> (Art, Text)`; die App ruft `getattr(st, Art)(Text)`).

Abschnitte: 1 Kanonform-Werkstatt (zwei Bäume, Wurzelwahl), 2 Gestalten zählen, 3 Symmetrie, 4 Kosten nach Familie, 5 Härtefall (Gabel, Spinne).
Zahlen in Texten entstehen aus der Rechnung (f-Strings) oder stehen in tests/test_claims.py. Zählweisen werden in jedem Text genannt (beschriftet gleichverteilt,
unbeschriftet gleichgewichtet); Schritte verschiedener Verfahren sind verschiedene Zähleinheiten und werden nur als Größenordnung verglichen."""

import math
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache

import bim_constants as C
import bim_messung as M
import bim_tabellen as T
import bim_zaehlen as Z
from bim_algorithm import (
    STUFEN,
    Register,
    ahu_paar,
    automorphismen,
    bfs_ordnung,
    bt_paar,
    kanonform,
    permutieren,
    wurzel_form,
)
from bim_rng import SplitMix64
from bim_trees import (
    adj_aus_kanten,
    blaetter,
    gradfolge,
    pruefer_decode,
    umbenennen,
    umbenennen_mit,
    zentrum,
    zufallsbaum,
    zufallscode,
)

MASK = (1 << 64) - 1


# ---------------------------------------------------------------------------------------------------------------------- Zahlen deutsch formatieren

def dz(x, stellen=2):
    """Zahl mit Dezimalkomma und Tausenderpunkt (14,3 / 1.296)."""
    s = f"{x:,.{stellen}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def ganz(n):
    return f"{int(n):,}".replace(",", ".")


def prozent(x, stellen=1):
    return dz(100.0 * x, stellen) + " %"


def mix_seed(*teile):
    """Zufalls-Seed aus mehreren Ganzzahlen (SplitMix64-Kette, kein hash())."""
    s = 0x9E3779B97F4A7C15
    for t in teile:
        s = SplitMix64((s ^ (int(t) & MASK)) & MASK).next_u64()
    return s


@dataclass(frozen=True)
class Settings:
    beispiel: str = C.DEFAULTS["beispiel"]
    wurzel: str = C.DEFAULTS["wurzel"]
    seed: int = C.DEFAULT_SEED
    n_zaehl: int = C.DEFAULT_N_ZAEHL
    n_symm: int = C.DEFAULT_N_SYMM
    familie: str = C.DEFAULTS["familie"]
    paartyp: str = C.DEFAULTS["paartyp"]
    n_kosten: int = C.DEFAULT_N_KOSTEN
    typ: str = C.DEFAULTS["typ"]
    k: int = C.DEFAULT_K


# ====================================================================================================================== 1 Kanonform-Werkstatt

B7_KANTEN = [(0, 1), (0, 2), (2, 3), (0, 4), (4, 5), (4, 6)]                # Knoten 0 = c, 1 = x (Blatt), 2 = y, 3 = y1, 4 = z, 5 = z1, 6 = z2
B7_UMBENENNUNG = [3, 5, 0, 6, 1, 4, 2]
GLEICHE_GRADFOLGE_KANTEN = [(0, 1), (0, 2), (0, 3), (3, 4), (4, 5), (4, 6)]  # Grade 3, 3, 2 und vier Blätter wie B7, aber die zwei Knoten vom Grad 3 sind nicht benachbart
P4_KANTEN = [(0, 1), (1, 2), (2, 3)]
P4_ANDERS_KANTEN = [(1, 0), (0, 3), (3, 2)]


def beispiel_baeume(name, seed):
    """Zwei Bäume (Nachbarlisten) zum gewählten Beispiel. Die ersten drei sind fest (von Hand gerechnet), die zwei Zufallsbäume hängen vom Zufalls-Seed ab."""
    if name == C.BEISPIELE[0]:
        b7 = adj_aus_kanten(7, B7_KANTEN)
        return b7, umbenennen_mit(b7, B7_UMBENENNUNG)
    if name == C.BEISPIELE[1]:
        return adj_aus_kanten(7, B7_KANTEN), adj_aus_kanten(7, GLEICHE_GRADFOLGE_KANTEN)
    if name == C.BEISPIELE[2]:
        return adj_aus_kanten(4, P4_KANTEN), adj_aus_kanten(4, P4_ANDERS_KANTEN)
    if name == C.BEISPIELE[3]:
        rng = SplitMix64(mix_seed(C.REIHE_APP, 1, seed))
        _, a1 = zufallsbaum(rng, C.N_ZUFALLSBAUM)
        return a1, umbenennen(a1, rng)
    if name == C.BEISPIELE[4]:
        rng = SplitMix64(mix_seed(C.REIHE_APP, 2, seed))
        n = C.N_ZUFALLSBAUM
        code = zufallscode(rng, n)
        a1 = adj_aus_kanten(n, pruefer_decode(code, n))
        k1 = kanonform(a1)
        for _ in range(200):                       # gemischter Code gibt selten dieselbe Gestalt; dann noch einmal mischen
            c2 = list(code)
            rng.shuffle(c2)
            a2 = adj_aus_kanten(n, pruefer_decode(c2, n))
            if kanonform(a2) != k1:
                return a1, umbenennen(a2, rng)
        raise RuntimeError("kein Paar mit gleicher Gradfolge und anderer Gestalt gefunden")
    raise ValueError(f"unbekanntes Beispiel {name}")


def wurzel_knoten(adj, wurzel_name):
    """Gewählter Aufhängeknoten für die Wurzel-Wahl der Werkstatt; None bei „Zentrum“ (dann zählt das Zentrum, bei zwei Zentren beide Hälften)."""
    if wurzel_name == C.WURZELN[0]:
        return None
    if wurzel_name == C.WURZELN[1]:
        return 0
    if wurzel_name == C.WURZELN[2]:
        return min(3, len(adj) - 1)
    if wurzel_name == C.WURZELN[3]:
        return min(blaetter(adj))
    raise ValueError(f"unbekannte Wurzelwahl {wurzel_name}")


def form_mit_wurzel(adj, wurzel_name):
    """Form der Klammerfolge mit der gewählten Wurzel: bei „Zentrum“ die Kanonform, sonst die Form, aufgehängt am gewählten Knoten."""
    w = wurzel_knoten(adj, wurzel_name)
    return kanonform(adj) if w is None else wurzel_form(adj, w)


def _ahu_tab(adj, reg):
    c = zentrum(adj)
    wurzeln = [(c[0], -1)] if len(c) == 1 else [(c[0], c[1]), (c[1], c[0])]
    zeilen = []
    for h, (w, v) in enumerate(wurzeln, start=1):
        ordnung, eltern = bfs_ordnung(adj, w, v)
        kinder = {u: [] for u in ordnung}
        et = {}
        for u in reversed(ordnung):
            ks = sorted(kinder[u])
            et[u] = reg.etikett(tuple(ks))
            zeilen.append({"Hälfte": h if len(c) == 2 else 0, "Knoten": u, "Kinder-Etiketten (sortiert)": ", ".join(str(x) for x in ks) or "–", "Etikett": et[u]})
            if u != w:
                kinder[eltern[u]].append(et[u])
    return zeilen


def ahu_tabellen(adj1, adj2):
    """Schritt-Tabellen des AHU für beide Bäume mit gemeinsamem Etiketten-Wörterbuch: gleiche Etiketten = gleiche Teilbäume."""
    reg = Register()
    return _ahu_tab(adj1, reg), _ahu_tab(adj2, reg)


@dataclass(frozen=True)
class Werkstatt:
    beispiel: str
    wurzel: str
    adj1: tuple
    adj2: tuple
    n1: int
    n2: int
    zentren1: tuple
    zentren2: tuple
    form1: str                 # mit der gewählten Wurzel
    form2: str
    kanon1: str                # mit dem Zentrum als Wurzel
    kanon2: str
    iso: bool                  # Entscheidung des AHU (Zentrum als Wurzel)
    form_gleich: bool          # gleiche Formen mit der gewählten Wurzel?
    gradfolge_gleich: bool
    aut1: int
    aut2: int
    ahu_schritte: int
    ahu_zaehler: tuple
    ahu1: tuple
    ahu2: tuple
    permutation: tuple | None  # (isomorph, geprüfte Permutationen) nur bei n <= 8
    bt: tuple                  # ((Stufe, Ergebnis, Schritte), ...)
    w1: int | None
    w2: int | None


def analyse_werkstatt(beispiel, wurzel, seed):
    a1, a2 = beispiel_baeume(beispiel, seed)
    iso, schritte, zaehler = ahu_paar(a1, a2)
    t1, t2 = ahu_tabellen(a1, a2)
    perm = permutieren(a1, a2, C.PERMUTIEREN_MAX_N) if len(a1) == len(a2) and len(a1) <= C.PERMUTIEREN_MAX_N else None
    bt = []
    for s in STUFEN:
        r, st, _ = bt_paar(a1, a2, s, C.GRENZE_FREI)
        bt.append((s, r, st))
    f1, f2 = form_mit_wurzel(a1, wurzel), form_mit_wurzel(a2, wurzel)
    return Werkstatt(
        beispiel, wurzel, tuple(tuple(x) for x in a1), tuple(tuple(x) for x in a2), len(a1), len(a2), tuple(zentrum(a1)), tuple(zentrum(a2)), f1, f2, kanonform(a1), kanonform(a2),
        iso, f1 == f2, gradfolge(a1) == gradfolge(a2), automorphismen(a1), automorphismen(a2), schritte, tuple(sorted(zaehler.items())), tuple(map(tuple_zeile, t1)),
        tuple(map(tuple_zeile, t2)), perm, tuple(bt), wurzel_knoten(a1, wurzel), wurzel_knoten(a2, wurzel),
    )


def tuple_zeile(z):
    return tuple(z.items())


def verdict_werkstatt(w):
    """Kanonform-Werkstatt: dieselbe Gestalt (isomorph)? Gleiche Formen mit der gewählten Wurzel?"""
    if w.n1 != w.n2:
        return "info", f"Verschiedene Knotenzahlen ({w.n1} und {w.n2}): nicht dieselbe Gestalt, ohne weitere Rechnung."
    wo = "mit dem Zentrum als Wurzel" if w.w1 is None else f"mit der Wurzel an Knoten {w.w1}" if w.w1 == w.w2 else f"mit der Wurzel an Knoten {w.w1} bzw. {w.w2}"
    if w.iso and w.form_gleich:
        extra = " Mit dem Zentrum als Wurzel gilt das immer." if w.w1 is not None else ""
        return "success", f"Dieselbe Gestalt (isomorph): Die Kanonformen {wo} sind gleich.{extra} Gleiche Form heißt gleiche Gestalt."
    if w.iso and not w.form_gleich:
        return "warning", (
            f"Falle: Die zwei Bäume sind dieselbe Gestalt (isomorph), aber {wo} kommen verschiedene Formen heraus: Der Knoten mit dieser Nummer ist in den beiden "
            f"Bäumen nicht derselbe Platz. Mit dem Zentrum als Wurzel sind die Formen gleich (Wurzel „Zentrum“ wählen)."
        )
    if not w.iso and w.gradfolge_gleich:
        return "success", ("Gleiche Gradfolge, aber nicht dieselbe Gestalt: Die Kanonformen sind verschieden. Die Gradfolge allein reicht als Vergleich nicht; "
                           "bei diesen zwei Bäumen unterscheiden erst die Teilbäume.")
    return "info", "Nicht dieselbe Gestalt (nicht isomorph): Die Kanonformen sind verschieden" + (" (schon die Gradfolgen sind verschieden)." if not w.gradfolge_gleich else ".")


def verdict_automorphismen(w):
    """Symmetrie des ersten Baums in Worten: |Aut| und beschriftete Bäume dieser Gestalt (n!/|Aut|)."""
    if w.aut1 == 1:
        return f"Der erste Baum hat keine Symmetrie (|Aut| = 1): alle {ganz(math.factorial(w.n1))} Umbenennungen seiner Knoten geben verschiedene beschriftete Bäume."
    return (f"Der erste Baum hat |Aut| = {ganz(w.aut1)} Symmetrien (Umbenennungen, die ihn nicht ändern); deshalb gibt es von seiner Gestalt "
            f"{ganz(math.factorial(w.n1) // w.aut1)} verschiedene beschriftete Bäume (n!/|Aut|, n = {w.n1}).")


@lru_cache(maxsize=4)
def wurzel_falle(n, seed):
    """Live: wie oft geben isomorphe Zufallspaare verschiedene Formen, aufgehängt an Knoten 0 gegen am Zentrum."""
    return M.wurzel_falle(n, C.FALLE_PAARE, mix_seed(C.REIHE_APP, 3, seed, n))


def verdict_falle(zeilen):
    """zeilen: Liste von {"n", "paare", "falsch_knoten0", "falsch_zentrum"}."""
    teile = [f"n = {z['n']}: {z['falsch_knoten0']} von {z['paare']}" for z in zeilen]
    maxz = max(z["falsch_zentrum"] for z in zeilen)
    if maxz != 0:
        return "error", f"FEHLER: Mit dem Zentrum als Wurzel kamen bei isomorphen Paaren verschiedene Formen heraus ({maxz} Fälle)."
    return "warning", (f"Die Wurzel am Knoten 0 erklärt isomorphe Paare fälschlich für verschieden: {'; '.join(teile)} (isomorphe Zufallspaare, T2 umbenannt). "
                       "Mit dem Zentrum als Wurzel waren es in jeder Zeile 0.")


# ====================================================================================================================== 2 Gestalten zählen

@lru_cache(maxsize=8)
def analyse_zaehlen(n):
    """Zählen bis n: Otter, Wurzelbäume, asymmetrische Gestalten, Aufzählung (live bis N_ENUM_LIVE, eingefroren bis N_ENUM_FROZEN), beide Anteile."""
    nn = max(n, 2)
    t = Z.freie_baeume_zahlen(nn)
    r = Z.wurzelbaeume_zahlen(nn)
    a = Z.asymmetrische_freie_zahlen(nn)
    zeilen = []
    for m in range(1, n + 1):
        cay = Z.cayley(m)
        zeilen.append({
            "n": m, "gestalten": t[m], "wurzelbaeume": r[m], "beschriftet": cay, "asymmetrisch": a[m], "mittlere_beschriftungen": Fraction(cay, 1) / t[m],
            "anteil_besch": (1 - Fraction(math.factorial(m) * a[m], cay)) if m >= 2 else Fraction(0), "anteil_unbesch": (1 - Fraction(a[m], t[m])) if m >= 2 else Fraction(0),
            "aufgezaehlt": None, "aufzaehlung_quelle": "",
        })
    for z in zeilen:
        m = z["n"]
        if m <= C.N_ENUM_LIVE:
            g = Z.gestalten_aufzaehlen(m)
            z["aufgezaehlt"], z["aufzaehlung_quelle"] = len(g), "live"
        elif m <= C.N_ENUM_FROZEN:
            tab = {e["n"]: e for e in T.lade()["enum"]}
            z["aufgezaehlt"], z["aufzaehlung_quelle"] = tab[m]["gestalten"], "eingefroren"
    return {"n": n, "zeilen": zeilen}


def verdict_zaehlen(a):
    n = a["n"]
    z = a["zeilen"][-1]
    if z["aufgezaehlt"] is not None and z["aufgezaehlt"] != z["gestalten"]:
        return "error", f"FEHLER: Aufzählung ({ganz(z['aufgezaehlt'])}) und Otter-Formel ({ganz(z['gestalten'])}) weichen bei n = {n} ab."
    if z["aufgezaehlt"] is not None:
        herkunft = "durch Aufzählung aller Wurzelbäume (live)" if z["aufzaehlung_quelle"] == "live" else "durch Aufzählung (eingefroren, tools/bim_make_tables.py)"
        zusatz = f"{ganz(z['aufgezaehlt'])} Gestalten {herkunft} und {ganz(z['gestalten'])} nach der Otter-Formel: gleich."
    else:
        zusatz = (f"{ganz(z['gestalten'])} Gestalten nach der Otter-Formel (aus den Zahlen der Wurzelbäume); aufgezählt sind nur n ≤ {C.N_ENUM_FROZEN}, "
                  f"dort stimmen beide Wege überein.")
    if n <= 6:
        zusatz += " Von n = 2 bis n = 6 hat jede Gestalt eine Symmetrie, es gibt keine asymmetrische."
    mittel = z["mittlere_beschriftungen"]
    return "success", (f"n = {n}: {zusatz} Beschriftet gezählt (jeder benannte Baum einzeln) sind es {ganz(z['beschriftet'])}, im Mittel {dz(float(mittel), 1)} Beschriftungen je Gestalt; "
                       f"gleichgewichtet über die Gestalten (unbeschriftet) zählt jede Gestalt einmal.")


# ====================================================================================================================== 3 Symmetrie

@lru_cache(maxsize=1)
def _exakt_live():
    n_max = C.N_EXAKT_LIVE
    return Z.freie_baeume_zahlen(n_max), Z.asymmetrische_freie_zahlen(n_max)


def anteile(n):
    """(Anteil beschriftet mit Symmetrie, Anteil unbeschriftet mit Symmetrie, Quelle) als Fraction: live (erzeugende Funktionen) bis N_EXAKT_LIVE, sonst eingefrorene exakte Zahlen."""
    if n <= C.N_EXAKT_LIVE:
        t, a = _exakt_live()
        cay = Z.cayley(n)
        return 1 - Fraction(math.factorial(n) * a[n], cay), 1 - Fraction(a[n], t[n]), "live"
    b, u = T.anteile_aus_tabelle(n)
    return b, u, "eingefroren"


@lru_cache(maxsize=16)
def analyse_symmetrie(n, seed):
    b, u, quelle = anteile(n)
    mit, ges = M.symmetrie_stichprobe(n, C.STICHPROBE_BAEUME, mix_seed(C.REIHE_APP, 4, seed, n))
    p = float(b)
    se = math.sqrt(p * (1 - p) / ges) if 0 < p < 1 else 0.0
    anteil = mit / ges
    z = (anteil - p) / se if se > 0 else (0.0 if anteil == p else math.inf)
    vor = None
    if n >= 3:
        vb, vu, _ = anteile(n - 1)
        vor = {"n": n - 1, "besch": vb, "unbesch": vu}
    return {"n": n, "besch": b, "unbesch": u, "quelle": quelle, "stichprobe": anteil, "mit": mit, "baeume": ges, "se": se, "z": z, "vor": vor}


def kurve_symmetrie():
    """Beide Anteile für n = 2..N_SYMM_MAX: [(n, beschriftet, unbeschriftet)] als Gleitkommazahlen (live bis N_EXAKT_LIVE, sonst eingefroren)."""
    return [(n, float(anteile(n)[0]), float(anteile(n)[1])) for n in range(C.N_SYMM_MIN, C.N_SYMM_MAX + 1)]


def _richtung(neu, alt):
    return "steigt" if neu > alt else "sinkt" if neu < alt else "bleibt gleich"


def verdict_symmetrie(a):
    n = a["n"]
    b, u = float(a["besch"]), float(a["unbesch"])
    kopf = f"n = {n}: Anteil mit Symmetrie beschriftet (jeder benannte Baum gleich wahrscheinlich) {dz(b, 3)}, unbeschriftet (jede Gestalt gleich wichtig) {dz(u, 3)}."
    if a["vor"] is None:
        return "info", kopf + " Für n = 2 gibt es nur eine Gestalt; ein Vergleich mit n − 1 entfällt."
    v = a["vor"]
    vb, vu = float(v["besch"]), float(v["unbesch"])
    vergleich = (f" Gegenüber n − 1 = {v['n']} ({dz(vb, 3)} beschriftet, {dz(vu, 3)} unbeschriftet) {_richtung(b, vb)} der beschriftete Anteil und {_richtung(u, vu)} der unbeschriftete."
                 + ("" if b > vb and u > vu else " Die Anteile wachsen also nicht bei jedem n."))
    if n <= 6:
        return "info", kopf + " Von n = 2 bis n = 6 hat jeder Baum eine Symmetrie: der Anteil ist 1, „fast alle Bäume sind symmetrisch“ sagt hier nichts." + vergleich
    stich = (f" Stichprobe: {a['mit']} von {ganz(a['baeume'])} gleichverteilt beschrifteten Zufallsbäumen haben eine Symmetrie ({dz(a['stichprobe'], 3)}; z = {dz(a['z'], 1)} gegen den exakten Wert).")
    art = "success" if abs(a["z"]) < C.Z_SCHWELLE else "warning"
    quelle = "erzeugende Funktionen (live)" if a["quelle"] == "live" else "erzeugende Funktionen, eingefroren"
    return art, kopf + vergleich + f" Exakt aus {quelle}." + stich


# ====================================================================================================================== 4 Kosten nach Familie

def n_gueltig(familie, n):
    """Spinne braucht n >= 16 (Beine der Länge L-1 >= 1)."""
    return not (familie == "Spinne" and n < M.SPINNE_MIN_N)


@lru_cache(maxsize=32)
def analyse_kosten(familie, paartyp, n, seed):
    """Kosten-Zelle: live (n bis N_KOSTEN_LIVE_MAX, Zufalls-Seed der Seitenleiste) oder eingefroren (n darüber); dazu die eingefrorenen Messreihen 1 und 2 derselben Zelle."""
    if not n_gueltig(familie, n):
        return {"art": "ungueltig", "familie": familie, "paartyp": paartyp, "n": n}
    if paartyp != C.PAARTYPEN[0] and not M.hat_zweite_gestalt(familie):
        return {"art": "keine_zweite_gestalt", "familie": familie, "paartyp": paartyp, "n": n}
    r1 = T.kosten_zelle(1, familie, paartyp, n) if T.hat_kosten_zelle(1, familie, paartyp, n) else None
    r2 = T.kosten_zelle(2, familie, paartyp, n) if T.hat_kosten_zelle(2, familie, paartyp, n) else None
    if n <= C.N_KOSTEN_LIVE_MAX:
        paare = M.paare_je_zelle(familie, paartyp, n, False)
        z = M.kosten_zelle(familie, paartyp, n, paare, M.zellen_seed(C.REIHE_APP, familie, paartyp, n, seed), C.GRENZE_FREI, mit_permutation=n <= C.PERMUTIEREN_MAX_N)
        s = M.zusammenfassung(z)
        return {"art": "live", "familie": familie, "paartyp": paartyp, "n": n, "zelle": s, "reihe1": r1, "reihe2": r2}
    return {"art": "eingefroren", "familie": familie, "paartyp": paartyp, "n": n, "zelle": r1, "reihe1": r1, "reihe2": r2}


def _stufen_name(s):
    return {"B1": "B1 (Grad, Eltern)", "B2": "B2 (+ Zentrum)", "B3": "B3 (+ Größe, Höhe)"}[s]


def _mit_untergrenze(x, grenze, anzahl):
    """Text für ein Mittel: „≥ x“, wenn Paare an der Grenze lagen (dann ist x eine Untergrenze)."""
    return f"{'≥ ' if grenze else ''}{ganz(round(x))}"


def kosten_tabelle(zelle):
    """Zeilen für die Anzeige: je Verfahren Median, Mittel (mit ≥ bei Grenze), Maximum, Paare an der Grenze."""
    if not zelle or not zelle.get("paare"):
        return []
    zeilen = [{"Verfahren": "AHU", "Median": ganz(round(zelle["ahu"]["median"])), "Mittel": ganz(round(zelle["ahu"]["mittel"])), "Maximum": ganz(zelle["ahu"]["max"]), "Grenze erreicht": f"0 von {zelle['paare']}"}]
    for s in STUFEN:
        d = zelle[s]
        zeilen.append({"Verfahren": f"Backtracking {_stufen_name(s)}", "Median": ("≥ " if d["grenze"] * 2 > zelle["paare"] else "") + ganz(round(d["median"])), "Mittel": _mit_untergrenze(d["mittel"], d["grenze"], zelle["paare"]),
                       "Maximum": ("≥ " if d["grenze"] else "") + ganz(d["max"]), "Grenze erreicht": f"{d['grenze']} von {zelle['paare']}"})
    return zeilen


def reihen_vergleich(a):
    """Mittel je Verfahren in der Live-Messung und in den zwei eingefrorenen Messreihen derselben Zelle („≥“, wo Paare die Grenze erreichten)."""
    zellen = [("live" if a["art"] == "live" else None, a["zelle"] if a["art"] == "live" else None), ("Messreihe 1 (eingefroren)", a.get("reihe1")), ("Messreihe 2 (eingefroren)", a.get("reihe2"))]
    zeilen = []
    for v in ("AHU",) + STUFEN:
        zeile = {"Verfahren": "AHU" if v == "AHU" else f"Backtracking {_stufen_name(v)}"}
        for name, z in zellen:
            if name is None:
                continue
            if not z or not z.get("paare"):
                zeile[name] = "–"
                continue
            d = z[v] if v != "AHU" else z["ahu"]
            zeile[name] = _mit_untergrenze(d["mittel"], d.get("grenze", 0), z["paare"])
        zeilen.append(zeile)
    return zeilen


def verdict_kosten(a):
    """Verdikt der Kosten-Zelle. Regeln (vorab): Vergleich nur über die Mediane (mit Hinweis, wenn Hälfte der Paare an der Grenze lag); „Größenordnung“ = Faktor höchstens 2."""
    fam, pt, n = a["familie"], a["paartyp"], a["n"]
    if a["art"] == "ungueltig":
        return "info", f"Die Familie {fam} braucht n ≥ {M.SPINNE_MIN_N} (Beine der Länge L − 1 ≥ 1); bitte ein größeres n wählen."
    if a["art"] == "keine_zweite_gestalt":
        return "info", (f"{fam} hat zu einer Knotenzahl nur eine Gestalt mit dieser Gradfolge: es gibt kein Paar „gleiche Gradfolge, nicht isomorph“, nur isomorphe Paare "
                        "(zwei Umbenennungen derselben Gestalt).")
    z = a["zelle"]
    if not z or not z.get("paare"):
        return "info", "Keine Paare in dieser Zelle."
    wo = "live gemessen" if a["art"] == "live" else "eingefroren (Messreihe 1)"
    n_text = f"n = {n}" if z["n_ist"] == n else f"n ≈ {n} (tatsächlich {z['n_ist']} Knoten)"
    kopf = (f"{fam}, {'isomorphe Paare' if pt == C.PAARTYPEN[0] else 'gleiche Gradfolge, nicht isomorph'}, {n_text}, {z['paare']} Paare, {wo}. Backtracking = Breitensuche, Stufen B1 bis B3, "
            f"Grenze {ganz(C.GRENZE_FREI)} geprüfte freie Kandidaten; AHU = Wörterbuch-Fassung. Zählregeln siehe oben, die Einheiten sind verschieden.")
    med_a = z["ahu"]["median"]
    teile = []
    schlecht = False
    for s in STUFEN:
        d = z[s]
        halb = d["grenze"] * 2 > z["paare"]
        faktor = d["median"] / med_a if med_a else math.inf
        if halb or faktor > 2:
            schlecht = True
        wort = "mindestens " if halb else ""
        if halb or faktor > 2:
            urteil = "deutlich mehr Schritte als AHU"
        elif faktor < 0.5:
            urteil = "deutlich weniger Schritte als AHU"
        else:
            urteil = "Schritte in derselben Größenordnung wie AHU"
        teile.append(f"{s}: Median {wort}{ganz(round(d['median']))} ({urteil}; bei {d['grenze']} von {z['paare']} Paaren Grenze erreicht)")
    text = f"{kopf} AHU: Median {ganz(round(med_a))}. " + "; ".join(teile) + "."
    if any(z[s]["grenze"] for s in STUFEN):
        text += " Wo die Grenze erreicht ist, sind Mittel und Maximum Untergrenzen („≥“), nicht Messwerte."
    return ("warning" if schlecht else "info"), text


@lru_cache(maxsize=16)
def kosten_reihen(familie, paartyp):
    """Eingefrorene Mittelwerte über n für das Diagramm: {Reihe: {Verfahren: [(n_ist, mittel, Paare an der Grenze, Paare)]}} (nur vorhandene Zellen)."""
    out = {}
    for reihe in (1, 2):
        serie = {v: [] for v in ("AHU",) + STUFEN}
        for n in C.N_KOSTEN_OPTIONEN:
            if not T.hat_kosten_zelle(reihe, familie, paartyp, n):
                continue
            z = T.kosten_zelle(reihe, familie, paartyp, n)
            serie["AHU"].append((z["n_ist"], z["ahu"]["mittel"], 0, z["paare"]))
            for s in STUFEN:
                serie[s].append((z["n_ist"], z[s]["mittel"], z[s]["grenze"], z["paare"]))
        out[reihe] = serie
    return out


# ====================================================================================================================== 5 Härtefall

@lru_cache(maxsize=32)
def analyse_haerte(typ, k):
    live = M.haertefall(typ, k, C.GRENZE_HAERTE_LIVE, M.haerte_seed(typ, k))
    return {"typ": typ, "k": k, "live": live, "frozen": T.haerte_zeile(typ, k)}


def haerte_tabelle(typ):
    """Eingefrorene Zeilen (Grenze 3.000.000) für alle k: Liste von Dicts für die Anzeige."""
    zeilen = []
    for h in T.lade()["haerte"][typ]:
        s = h["stufen"]
        zeilen.append({"k": h["k"], "n": h["n"], "AHU": h["ahu"], "B1": s["B1"]["schritte"], "B1 Grenze": s["B1"]["ergebnis"] is None, "B2": s["B2"]["schritte"], "B2 Grenze": s["B2"]["ergebnis"] is None,
                       "B3": s["B3"]["schritte"], "B3 Grenze": s["B3"]["ergebnis"] is None, "B3 Kopie": s["B3"]["kopie"], "B3 Kopie Grenze": s["B3"]["kopie_ergebnis"] is None})
    return zeilen


def _zahl_grenze(schritte, ergebnis):
    return ("≥ " if ergebnis is None else "") + ganz(schritte)


def verdict_haerte(a):
    """Gabel/Spinne: Breitensuche, Stufen B1 bis B3, das gebaute Paar; die Gegenlage (AHU, Kopie) steht daneben. Werte der Anzeige: live mit Grenze 200.000, Tabelle mit 3.000.000."""
    typ, k = a["typ"], a["k"]
    h = a["live"]
    s = h["stufen"]
    wie = ("Gabel (L = 3, n = 9k + 1): k Äste, ein Ast hat die Gabelung eine Stelle höher" if typ == "Gabel"
           else "Spinne (L = 4): Beine (5, 5, 4, …, 4) gegen (5, 5, 5, 3, 4, …, 4), gleiche Knotenzahl, Gradfolge, Zentrum und Höhe")
    teile = [f"{x}: {_zahl_grenze(s[x]['schritte'], s[x]['ergebnis'])}" for x in STUFEN]
    kopie = f"Kopie von T1 (isomorph): B1 {_zahl_grenze(s['B1']['kopie'], s['B1']['kopie_ergebnis'])}, B3 {_zahl_grenze(s['B3']['kopie'], s['B3']['kopie_ergebnis'])}"
    if all(s[x]["ergebnis"] is False for x in STUFEN):
        art = "warning" if max(s[x]["schritte"] for x in STUFEN) > 5 * h["ahu"] else "info"
    else:
        art = "warning"
    text = (f"{wie}; k = {k}, n = {h['n']}, ein gebautes Paar (Breitensuche, Stufen B1 bis B3). Schritte des Backtrackings bis zur Antwort „nicht isomorph“: {', '.join(teile)} "
            f"(Grenze {ganz(C.GRENZE_HAERTE_LIVE)} geprüfte freie Kandidaten, „≥“ = Grenze erreicht); AHU: {ganz(h['ahu'])} Schritte. {kopie}. "
            "Die Einheiten sind verschieden, nur die Größenordnungen sind vergleichbar; Tiefensuche und „engstes Feld zuerst“ sind nicht gemessen.")
    return art, text
