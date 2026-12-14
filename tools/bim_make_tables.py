"""Erzeugt die eingefrorenen Messtabellen `bim_tables.json` neu; mit `--check` rechnet es die kleinen Zellen neu und vergleicht.

Aufruf (aus dem Demo-Ordner; Python des Test-venv, jeder Aufruf mit `< /dev/null`, `OMP_NUM_THREADS=1`):
  python tools/bim_make_tables.py            # alles rechnen (einige Minuten), schreibt bim_tables.json und gibt GESAMT aus
  python tools/bim_make_tables.py --check    # nur die kleinen Zellen neu rechnen und mit der Datei vergleichen (Sekunden)

ENTSCHEIDUNGSREGELN VOR DEM LAUF (nichts davon wurde nach Ansicht von Messwerten geändert):
* Zwei Messreihen für das Raster der Kosten: REIHE_TABELLEN (Reihe 1) und REIHE_GEGENPROBE (Reihe 2), gleiche Zellen, verschiedene Zufalls-Seeds. Eine Aussage der README
  über das Raster gilt nur, wenn sie in beiden Reihen gilt; Abweichungen zwischen den Reihen werden in der README genannt.
* Zelle = (Familie, Paartyp, nominelles n); Paare je Zelle `PAARE_TABELLE` (Zufall und Raupe 40, Pfad, Stern und Spinne isomorph 10, Spinne nicht isomorph 6 bis n = 64, sonst 3).
  Grenze je Paar und Stufe: 200.000 geprüfte freie Kandidaten; erreicht = „mindestens“ (zensiert), nie als Messwert behandelt.
* Härtefälle: Grenze 3.000.000, ein fest benanntes Paar je (Typ, k), Zufalls-Seed `haerte_seed(typ, k)`; k = 4 bis 12 (Gabel: n = 9k + 1; Spinne: L = 4).
* Wurzel-Falle: je n (10, 50, 200) 300 isomorphe Zufallspaare.
* Symmetrie-Stichprobe: gleichverteilte beschriftete Bäume, Zahlen siehe STICHPROBE_TABELLE; exakte Anteile aus erzeugenden Funktionen (n bis 100) und, bis n = 14,
  aus der Aufzählung aller Wurzelbäume (beide Wege müssen übereinstimmen: jede Abweichung ist ein Fehler).
* Prüfungen (jede Verletzung ist ein Fehler): jede Stufe B1 bis B3 und AHU liefern auf jedem Paar dasselbe Ergebnis (wenn die Grenze nicht erreicht ist); die Otter-Zahlen
  stimmen mit der Aufzählung überein; das Zentrum als Wurzel gibt auf isomorphen Paaren immer gleiche Formen."""

import argparse
import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import bim_constants as C  # noqa: E402
import bim_messung as M  # noqa: E402
import bim_zaehlen as Z  # noqa: E402

DATEI = Path(__file__).resolve().parent.parent / "bim_tables.json"
REIHEN = {1: C.REIHE_TABELLEN, 2: C.REIHE_GEGENPROBE}
CHECK_N_MAX = 64            # --check rechnet nur Kosten-Zellen mit n <= CHECK_N_MAX neu
CHECK_K_MAX = 7             # Härtefälle bis k (mit Grenze 3.000.000 nur dort, wo sie nicht erreicht wird)
CHECK_ENUM_MAX = 12
CHECK_EXAKT_MAX = 40
CHECK_STICHPROBE = (20, 25)
ENUM_N = tuple(range(1, C.N_ENUM_FROZEN + 1))


class Zaehler:
    def __init__(self):
        self.n = 0
        self.fehler = 0
        self.meldungen = []

    def pruefe(self, ok, text):
        self.n += 1
        if not ok:
            self.fehler += 1
            if len(self.meldungen) < 30:
                self.meldungen.append(text)


def zellen(familie):
    """(Paartyp, n)-Zellen der Familie in Reihenfolge."""
    out = []
    for pt in C.PAARTYPEN:
        if pt != C.PAARTYPEN[0] and not M.hat_zweite_gestalt(familie):
            continue
        for n in C.N_KOSTEN_OPTIONEN:
            if familie == "Spinne" and n < M.SPINNE_MIN_N:
                continue
            out.append((pt, n))
    return out


def kosten_zeile(reihe, familie, paartyp, n, z):
    paare = M.paare_je_zelle(familie, paartyp, n, True)
    seed = M.zellen_seed(REIHEN[reihe], familie, paartyp, n, 0)
    zelle = M.kosten_zelle(familie, paartyp, n, paare, seed, C.GRENZE_FREI, mit_permutation=n <= C.PERMUTIEREN_MAX_N)
    z.pruefe(zelle["ergebnis_falsch"] == 0, f"Kosten {familie} {paartyp} n={n} Reihe {reihe}: Stufe oder Permutation weicht von AHU ab")
    z.pruefe(zelle["paare"] > 0, f"Kosten {familie} {paartyp} n={n} Reihe {reihe}: kein Paar behalten")
    s = M.zusammenfassung(zelle)
    return {"reihe": reihe, "familie": familie, "paartyp": paartyp, "n": n, "paare_angefragt": paare, **s}


def haerte_zeile(typ, k, grenze, z):
    h = M.haertefall(typ, k, grenze, M.haerte_seed(typ, k))
    z.pruefe(h["ahu_iso"] is False, f"Härtefall {typ} k={k}: AHU hält das Paar für isomorph")
    for s, v in h["stufen"].items():
        z.pruefe(v["ergebnis"] in (False, None), f"Härtefall {typ} k={k} {s}: hält das Paar für isomorph")
        if "kopie_ergebnis" in v:
            z.pruefe(v["kopie_ergebnis"] in (True, None), f"Härtefall {typ} k={k} {s}: erkennt die Kopie nicht")
    return h


def enum_zeile(n, z):
    g = Z.gestalten_aufzaehlen(n)
    r = len(Z.wurzelbaeume_bis(n)[n])
    asym = sum(1 for a in g.values() if a == 1)
    t = Z.freie_baeume_zahlen(n)[n]
    a = Z.asymmetrische_freie_zahlen(max(n, 2))[n]
    z.pruefe(len(g) == t, f"Aufzählung n={n}: {len(g)} Gestalten gegen Otter {t}")
    z.pruefe(asym == a, f"Aufzählung n={n}: {asym} asymmetrisch gegen erzeugende Funktionen {a}")
    z.pruefe(sum(math.factorial(n) // v for v in g.values()) == (1 if n <= 2 else n ** (n - 2)), f"Aufzählung n={n}: Summe n!/|Aut| != n^(n-2)")
    return {"n": n, "wurzelbaeume": r, "gestalten": len(g), "asymmetrisch": asym}


def exakt_zeile(n, a_liste, t_liste):
    return {"a": a_liste[n], "t": t_liste[n]}


def stichprobe_zeile(n, baeume):
    mit, ges = M.symmetrie_stichprobe(n, baeume, C.REIHE_TABELLEN * 10 + n)
    return {"n": n, "baeume": ges, "mit_symmetrie": mit}


def rechne(check):
    z = Zaehler()
    t0 = time.time()
    tab = {"meta": {}}
    print("Aufzählung und exakte Zahlen ...", flush=True)
    tab["enum"] = [enum_zeile(n, z) for n in ENUM_N if not check or n <= CHECK_ENUM_MAX]
    n_max = C.N_SYMM_MAX if not check else CHECK_EXAKT_MAX
    a_liste = Z.asymmetrische_freie_zahlen(n_max)
    t_liste = Z.freie_baeume_zahlen(n_max)
    tab["exakt"] = {str(n): exakt_zeile(n, a_liste, t_liste) for n in range(2, n_max + 1)}
    print(f"  {time.time() - t0:.0f} s; Stichproben Symmetrie ...", flush=True)
    tab["stichprobe"] = [stichprobe_zeile(n, b) for n, b in C.STICHPROBE_TABELLE.items() if not check or n in CHECK_STICHPROBE]
    print(f"  {time.time() - t0:.0f} s; Wurzel-Falle ...", flush=True)
    tab["falle"] = [M.wurzel_falle(n, C.FALLE_PAARE, C.REIHE_TABELLEN * 100 + n) for n in C.FALLE_N]
    for f in tab["falle"]:
        z.pruefe(f["falsch_zentrum"] == 0, f"Wurzel-Falle n={f['n']}: Zentrum als Wurzel gibt verschiedene Formen für isomorphe Bäume")
    print(f"  {time.time() - t0:.0f} s; Kosten ...", flush=True)
    tab["kosten"] = []
    for reihe in REIHEN:
        if check and reihe == 2:
            continue
        for fam in C.FAMILIEN:
            for pt, n in zellen(fam):
                if check and n > CHECK_N_MAX:
                    continue
                tab["kosten"].append(kosten_zeile(reihe, fam, pt, n, z))
        print(f"  Reihe {reihe} fertig: {time.time() - t0:.0f} s", flush=True)
    print(f"  {time.time() - t0:.0f} s; Härtefälle ...", flush=True)
    tab["haerte"] = {}
    for typ in C.TYPEN_HAERTE:
        ks = [k for k in range(C.K_MIN, C.K_MAX + 1) if not check or k <= CHECK_K_MAX]
        tab["haerte"][typ] = [haerte_zeile(typ, k, C.GRENZE_HAERTE_TABELLE, z) for k in ks]
    tab["meta"] = {"reihe1": C.REIHE_TABELLEN, "reihe2": C.REIHE_GEGENPROBE, "pruefungen": z.n, "fehler": z.fehler, "grenze_frei": C.GRENZE_FREI, "grenze_haerte": C.GRENZE_HAERTE_TABELLE}
    print(f"  {time.time() - t0:.0f} s", flush=True)
    return tab, z


def gleich(a, b, pfad=""):
    """Vergleicht rekursiv; ganze Zahlen exakt, Gleitkommazahlen mit relativer Toleranz 1e-9, Rest exakt. Gibt die Liste der Abweichungen zurück."""
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in set(a) | set(b):
            if k not in a or k not in b:
                out.append(f"{pfad}/{k}: nur in einer Seite")
            else:
                out += gleich(a[k], b[k], f"{pfad}/{k}")
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{pfad}: Länge {len(a)} gegen {len(b)}"]
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += gleich(x, y, f"{pfad}[{i}]")
        return out
    if isinstance(a, float) or isinstance(b, float):
        ok = math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)
        return [] if ok else [f"{pfad}: {a} gegen {b}"]
    return [] if a == b else [f"{pfad}: {a} gegen {b}"]


def teilmenge(tab, neu):
    """Aus der vollen Datei nur die Zellen, die `neu` (Check-Lauf) enthält."""
    out = {}
    ns = {y["n"] for y in neu["enum"]}
    out["enum"] = [x for x in tab["enum"] if x["n"] in ns]
    out["exakt"] = {k: v for k, v in tab["exakt"].items() if k in neu["exakt"]}
    out["stichprobe"] = [x for x in tab["stichprobe"] if x["n"] in {y["n"] for y in neu["stichprobe"]}]
    out["falle"] = tab["falle"]
    schl = {(y["reihe"], y["familie"], y["paartyp"], y["n"]) for y in neu["kosten"]}
    out["kosten"] = [x for x in tab["kosten"] if (x["reihe"], x["familie"], x["paartyp"], x["n"]) in schl]
    out["haerte"] = {typ: [x for x in tab["haerte"][typ] if x["k"] in {y["k"] for y in neu["haerte"][typ]}] for typ in neu["haerte"]}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="kleine Zellen neu rechnen und mit der Datei vergleichen")
    args = ap.parse_args()
    tab, z = rechne(args.check)
    if args.check:
        alt = json.loads(DATEI.read_text(encoding="utf-8"))
        neu = {k: v for k, v in tab.items() if k != "meta"}
        diffs = gleich(teilmenge(alt, neu), neu)
        print(f"GESAMT: {z.n} Prüfungen, {z.fehler} Fehler (davon {len(diffs)} abweichende Zeilen gegen die Datei)")
        for d in diffs[:20] + z.meldungen[:20]:
            print("  ", d)
        sys.exit(1 if z.fehler or diffs else 0)
    DATEI.write_text(json.dumps(tab, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"GESAMT: {z.n} Prüfungen, {z.fehler} Fehler")
    for m in z.meldungen:
        print("  ", m)
    sys.exit(1 if z.fehler else 0)


if __name__ == "__main__":
    main()
