"""Behauptungen der README: jede Zahl und jede Tabellenzeile wird aus `bim_tables.json` bzw. durch Neurechnen nachgerechnet und muss im README-Text stehen.

Die Tests lesen README und App-Quelltext als Text; eine Zahl, die dort geändert wird, ohne dass die Messung sie belegt, bricht hier."""

import math
import re
import subprocess
import sys
from pathlib import Path

import pytest

import bim_constants as C
import bim_evaluation as EV
import bim_tabellen as T
import bim_zaehlen as Z
from bim_algorithm import ahu_paar
from bim_trees import pfad, stern

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
APP = (ROOT / "app.py").read_text(encoding="utf-8")
ISO, NICHT_ISO = C.PAARTYPEN
NS = C.N_KOSTEN_OPTIONEN


def kz(reihe, fam, pt, n):
    return T.kosten_zelle(reihe, fam, pt, n)


def verh(reihe, fam, pt, n, stufe):
    z = kz(reihe, fam, pt, n)
    return z[stufe]["verhaeltnis"]


def test_filter_spart_erst_bei_grossen_isomorphen_zufallspaaren():
    for reihe in (1, 2):
        for n in NS:
            z = kz(reihe, "Zufall", NICHT_ISO, n)
            assert z["B3"]["mittel"] > max(z["B1"]["mittel"], z["B2"]["mittel"]), (reihe, n)
            assert max(z[s]["mittel"] for s in ("B1", "B2", "B3")) < z["ahu"]["mittel"], (reihe, n)
            if n <= 64:
                z = kz(reihe, "Zufall", ISO, n)
                assert z["B3"]["mittel"] > max(z["B1"]["mittel"], z["B2"]["mittel"]), (reihe, n)
        z = kz(reihe, "Zufall", ISO, 1024)
        assert z["B3"]["mittel"] < min(z["B1"]["mittel"], z["B2"]["mittel"])
    assert "Der Filter spart also erst bei großen isomorphen Paaren" in README
    assert "spart bei Zufallsbäumen gegenüber B1 und B2 viel" not in APP


def zeile(reihe, fam, pt, n):
    z = kz(reihe, fam, pt, n)

    def f(d):
        return ("≥ " if d["grenze"] else "") + EV.ganz(round(d["mittel"]))

    return f"| {z['n_ist']} | {EV.ganz(round(z['ahu']['mittel']))} | {f(z['B1'])} | {f(z['B2'])} | {f(z['B3'])} |"


# ---------------------------------------------------------------------------------------------------------------------------------- Tabellen der README

@pytest.mark.parametrize("fam,pt", [("Zufall", ISO), ("Zufall", NICHT_ISO), ("Pfad", ISO), ("Spinne", ISO), ("Spinne", NICHT_ISO)])
def test_readme_tabellenzeilen_stehen_so_in_der_tabelle_messreihe_1(fam, pt):
    for n in (16, 64, 256, 1024):
        assert zeile(1, fam, pt, n) in README, (fam, pt, n)


@pytest.mark.parametrize("typ", C.TYPEN_HAERTE)
def test_readme_haertefall_zeilen_stehen_so_in_der_tabelle(typ):
    for h in T.lade()["haerte"][typ]:
        s = h["stufen"]

        def g(x):
            return ("≥ " if s[x]["ergebnis"] is None else "") + EV.ganz(s[x]["schritte"])

        kopie = ("≥ " if s["B3"]["kopie_ergebnis"] is None else "") + EV.ganz(s["B3"]["kopie"])
        assert f"| {h['k']} | {h['n']} | {EV.ganz(h['ahu'])} | {g('B1')} | {g('B2')} | {g('B3')} | {kopie} |" in README, (typ, h["k"])


def test_zwei_messreihen_haben_gleiche_zellen_und_verschiedene_seeds():
    assert T.lade()["meta"]["reihe1"] != T.lade()["meta"]["reihe2"]
    assert C.REIHE_TABELLEN != C.REIHE_GEGENPROBE != C.REIHE_APP


# ---------------------------------------------------------------------------------------------------------------------------------- Zählen und Symmetrie

def test_gestalten_zahlen_der_readme():
    t = Z.freie_baeume_zahlen(30)
    assert (t[10], t[12], t[14], t[30]) == (106, 551, 3159, 14830871802)
    for text in ("t(10) = 106", "t(12) = 551", "t(14) = 3.159", "t(30) = 14.830.871.802", "genau 10^8 Bäume"):
        assert text in README, text
    assert Z.cayley(10) == 10**8
    for n in range(1, 15):
        assert len(Z.gestalten_aufzaehlen(n)) == t[n]


def test_asymmetrische_zahlen_der_readme():
    a = Z.asymmetrische_freie_zahlen(10)
    assert (a[7], a[8], a[10]) == (1, 1, 6) and "a(7) = 1, a(8) = 1, a(10) = 6" in README
    assert "Von n = 2 bis n = 6 hat jede Gestalt eine Symmetrie" in README and all(a[n] == 0 for n in range(2, 7))


def test_anteile_der_readme_beschriftet_und_unbeschriftet():
    b = {n: float(EV.anteile(n)[0]) for n in (7, 8, 9, 18, 30)}
    u = {n: float(EV.anteile(n)[1]) for n in (7, 8, 9, 18)}
    for n, v in b.items():
        assert f"n = {n}: {EV.dz(v, 3)}" in README, (n, v)
    for n, v in u.items():
        assert f"n = {n}: {EV.dz(v, 3)}" in README, (n, v)
    sink_b = [n for n in range(8, 33) if EV.anteile(n)[0] < EV.anteile(n - 1)[0]]
    sink_u = [n for n in range(8, 33) if EV.anteile(n)[1] < EV.anteile(n - 1)[1]]
    assert sink_b == [9, 11, 13] and sink_u == [9, 11]
    assert all(EV.anteile(n)[0] < EV.anteile(n)[1] for n in range(7, 33))
    assert "bei n = 9, 11 und 13 (n = 7 bis 32)" in README and "nur bei n = 9 und 11 (n = 7 bis 32)" in README


def test_stichprobe_und_exakte_werte_der_readme():
    s = {r["n"]: r for r in T.lade()["stichprobe"]}
    for n in (20, 40, 100):
        assert s[n]["baeume"] == 20000
        assert EV.dz(s[n]["mit_symmetrie"] / s[n]["baeume"], 4) in README, n
        assert EV.dz(float(EV.anteile(n)[0]), 4) in README, n
        se = math.sqrt(float(EV.anteile(n)[0]) * (1 - float(EV.anteile(n)[0])) / s[n]["baeume"])
        assert abs(s[n]["mit_symmetrie"] / s[n]["baeume"] - float(EV.anteile(n)[0])) < 4 * se + 1e-9, n   # Stichprobe im Rahmen des Standardfehlers


def test_wurzel_falle_zahlen_der_readme():
    f = {r["n"]: r for r in T.lade()["falle"]}
    assert (f[10]["falsch_knoten0"], f[50]["falsch_knoten0"], f[200]["falsch_knoten0"]) == (263, 290, 298)
    assert all(r["paare"] == 300 and r["falsch_zentrum"] == 0 for r in f.values())
    for text in ("263 von 300 isomorphen Zufallspaaren (n = 10; erwartet rund 257 ± 6)","263 von 300 isomorphen Zufallspaaren bei n = 10, 290 bei n = 50, 298 bei n = 200"):
        assert text in README, text
    for n in C.FALLE_N:                                                          # live mit anderem Zufalls-Seed: dieselbe Aussage
        z = EV.wurzel_falle(n, 35)
        assert z["falsch_zentrum"] == 0 and z["falsch_knoten0"] > 0.8 * z["paare"]


# ---------------------------------------------------------------------------------------------------------------------------------- Kosten

def test_ahu_schritte_je_knoten_der_readme():
    for reihe in (1, 2):
        for n in (64, 128, 256, 1024):
            z = kz(reihe, "Zufall", ISO, n)
            assert 3.3 <= z["ahu"]["mittel"] / (2 * n) <= 3.5, (reihe, n)
    assert EV.dz(kz(1, "Zufall", ISO, 64)["ahu"]["mittel"] / 128, 2) == "3,38" and EV.dz(kz(1, "Zufall", ISO, 1024)["ahu"]["mittel"] / 2048, 2) == "3,44"
    for fam in ("Zufall", "Pfad", "Stern", "Raupe", "Spinne"):
        for reihe in (1, 2):
            z = kz(reihe, fam, ISO, 1024)
            assert 2.99 <= z["ahu"]["mittel"] / (2 * z["n_ist"]) <= 4.0, (fam, reihe)
    assert "3,38 bei n = 64, 3,44 bei n = 1024" in README and "zwischen 3,0 (Pfad) und 4,0 (Stern)" in README


def test_ahu_handwerte_stehen_in_der_readme():
    assert [ahu_paar(a, a)[1] // 2 for a in (pfad(5), stern(5), pfad(4))] == [14, 16, 8]
    assert "Pfad aus fünf Knoten 14, Stern mit fünf Knoten 16, Pfad aus vier Knoten 8" in README


def test_zufall_isomorph_b1_b2_kleiner_bis_128_und_viel_groesser_bei_1024_b3_gleichauf():
    for reihe in (1, 2):
        for n in (8, 16, 32, 64, 128):
            assert verh(reihe, "Zufall", ISO, n, "B1") < 1 and verh(reihe, "Zufall", ISO, n, "B2") < 1, (reihe, n)
        assert verh(reihe, "Zufall", ISO, 1024, "B1") >= 7 and verh(reihe, "Zufall", ISO, 1024, "B2") >= 15
        for n in NS:
            assert 0.9 <= verh(reihe, "Zufall", ISO, n, "B3") <= 1.1, (reihe, n)
    z1, z2 = kz(1, "Zufall", ISO, 1024), kz(2, "Zufall", ISO, 1024)
    assert (z1["B1"]["grenze"], z2["B1"]["grenze"], z1["B2"]["grenze"], z2["B2"]["grenze"]) == (4, 3, 15, 12)
    assert "bei 3 bis 4 von 40 Paaren (B1) und 12 bis 15 von 40 (B2)" in README and z1["paare"] == z2["paare"] == 40


def test_zufall_nicht_isomorph_alle_stufen_unter_ahu():
    for reihe in (1, 2):
        for n in NS:
            for s in ("B1", "B2", "B3"):
                v = verh(reihe, "Zufall", NICHT_ISO, n, s)
                assert 0.4 <= v <= 0.8, (reihe, n, s, v)
                assert kz(reihe, "Zufall", NICHT_ISO, n)[s]["grenze"] == 0


def test_pfad_und_stern_aussagen():
    for reihe in (1, 2):
        assert verh(reihe, "Pfad", ISO, 1024, "B1") >= 20
        for n in NS:
            assert 0.7 <= verh(reihe, "Pfad", ISO, n, "B2") <= 0.8, (reihe, n)
            if n >= 16:
                assert 1.0 <= verh(reihe, "Pfad", ISO, n, "B3") <= 1.1, (reihe, n)
        for n in (64, 128, 256, 1024):
            for s, ziel in (("B1", 0.25), ("B2", 0.5), ("B3", 0.75)):
                assert abs(verh(reihe, "Stern", ISO, n, s) - ziel) < 0.01, (reihe, n, s)


def test_raupe_aussagen():
    for reihe in (1, 2):
        for n in (64, 128, 256, 1024):
            for s in ("B1", "B2", "B3"):
                v_iso, v_non = verh(reihe, "Raupe", ISO, n, s), verh(reihe, "Raupe", NICHT_ISO, n, s)
                assert v_non <= 0.25, (reihe, n, s)
                if (reihe, n, s) == (2, 256, "B2"):
                    assert v_iso > 3 and kz(reihe, "Raupe", ISO, n)["B2"]["grenze"] == 1
                else:
                    assert 0.4 <= v_iso <= 1.0, (reihe, n, s, v_iso)


def test_spinne_aussagen():
    for reihe in (1, 2):
        for n in (64, 128, 256, 1024):
            assert verh(reihe, "Spinne", ISO, n, "B1") >= 25 and verh(reihe, "Spinne", ISO, n, "B2") >= 25, (reihe, n)
        for n in (16, 32, 64, 128, 256, 1024):
            assert 0.89 <= verh(reihe, "Spinne", ISO, n, "B3") <= 1.0, (reihe, n)
        for n in (256, 1024):
            z = kz(reihe, "Spinne", NICHT_ISO, n)
            assert z["paare"] == 3 and all(z[s]["grenze"] == 3 for s in ("B1", "B2", "B3"))
        assert 1500 <= kz(reihe, "Spinne", NICHT_ISO, 256)["ahu"]["mittel"] <= 1530 and 6100 <= kz(reihe, "Spinne", NICHT_ISO, 1024)["ahu"]["mittel"] <= 6140
    assert kz(1, "Spinne", ISO, 256)["n_ist"] == 243 and kz(1, "Spinne", ISO, 1024)["n_ist"] == 995


def test_permutieren_n_8():
    assert kz(1, "Zufall", NICHT_ISO, 8)["perm"]["mittel"] == 40320 == math.factorial(8) and kz(2, "Zufall", NICHT_ISO, 8)["perm"]["mittel"] == 40320
    assert kz(1, "Raupe", NICHT_ISO, 8)["perm"]["mittel"] == 40320
    assert EV.ganz(round(kz(1, "Zufall", ISO, 8)["perm"]["mittel"])) == "13.881" and EV.ganz(round(kz(2, "Zufall", ISO, 8)["perm"]["mittel"])) == "10.673"
    assert "13.881 (Reihe 1) und 10.673 (Reihe 2)" in README and "8! = 40.320" in README


def test_haertefall_aussagen_der_readme():
    g = T.lade()["haerte"]["Gabel"]
    for h in g:
        if h["k"] <= 9:
            assert h["stufen"]["B2"]["ebene1"] == h["stufen"]["B3"]["ebene1"] == math.factorial(h["k"]), h["k"]
        else:
            assert all(h["stufen"][s]["ergebnis"] is None for s in ("B1", "B2", "B3")), h["k"]
        assert h["n"] == 9 * h["k"] + 1 and h["ahu"] < 750 and h["stufen"]["B3"]["kopie"] <= 652
    assert g[0]["stufen"]["B2"]["schritte"] == 234 and g[5]["stufen"]["B2"]["schritte"] == 2801054
    sp = T.lade()["haerte"]["Spinne"]
    assert sp[0]["stufen"]["B3"]["schritte"] == 98 and sp[-1]["stufen"]["B3"]["schritte"] == 1979802
    assert [h["k"] for h in sp if h["stufen"]["B1"]["ergebnis"] is None][0] == 10 and [h["k"] for h in sp if h["stufen"]["B2"]["ergebnis"] is None][0] == 9
    assert all(h["ahu"] < 350 and h["stufen"]["B3"]["kopie"] <= 316 and h["stufen"]["B3"]["ergebnis"] is False for h in sp)
    for text in ("k = 4 bis 9: 24 bis 362.880", "von 234 auf 2.801.054", "unter 750 Schritten (k ≤ 12, n ≤ 109)", "höchstens 652", "von 98 (k = 4) auf 1.979.802 (k = 12)", "unter 350 Schritten", "höchstens 316"):
        assert text in README, text
    assert math.factorial(4) == 24 and math.factorial(9) == 362880


def test_korrekturen_gegenueber_dem_plan_zahlen():
    z1, z2 = kz(1, "Zufall", ISO, 1024), kz(2, "Zufall", ISO, 1024)
    med = {(r, s): kz(r, "Zufall", ISO, 1024)[s]["median"] / kz(r, "Zufall", ISO, 1024)["ahu"]["median"] for r in (1, 2) for s in ("B1", "B2")}
    assert [EV.dz(med[(2, "B1")], 1), EV.dz(med[(1, "B1")], 1), EV.dz(med[(2, "B2")], 1), EV.dz(med[(1, "B2")], 1)] == ["3,5", "3,3", "12,3", "15,6"]
    assert "B1 das 3,3- bis 3,5-Fache, B2 das 12,3- bis 15,6-Fache" in README
    assert (EV.dz(z1["B1"]["verhaeltnis"], 1), EV.dz(z2["B1"]["verhaeltnis"], 1), EV.dz(z1["B2"]["verhaeltnis"], 1), EV.dz(z2["B2"]["verhaeltnis"], 1)) == ("8,3", "8,0", "16,5", "15,8")
    assert "B1 mindestens 8,3 und 8,0, B2 mindestens 16,5 und 15,8" in README


def test_preset_hilfen_und_app_nennen_nur_gemessene_zahlen():
    assert EV.analyse_zaehlen(12)["zeilen"][-1]["gestalten"] == 551 and "551 Gestalten" in C.PRESET_HELP["Gestalten zählen: n = 12"]
    assert C.GRENZE_FREI == 200_000 and "200.000" in README and "200.000" in APP and C.GRENZE_HAERTE_TABELLE == 3_000_000 and "3.000.000" in README
    assert "unter tausend Schritte" in C.PRESET_HELP["Härtefall Gabel k = 10"] and EV.analyse_haerte("Gabel", 10)["live"]["ahu"] < 1000
    assert "Grenze von 200.000" in C.PRESET_HELP["Härtefall Gabel k = 10"]


# ---------------------------------------------------------------------------------------------------------------------------------- README-Pflege

def test_readme_zahl_der_tests_stimmt_mit_der_sammlung():
    m = re.search(r"\*\*(\d+) Tests\*\*", README)
    assert m is not None, "keine Testzahl im README"
    res = subprocess.run([sys.executable, "-B", "-m", "pytest", "tests", "--collect-only", "-q", "-p", "no:cacheprovider"], capture_output=True, text=True, encoding="utf-8",
                         cwd=ROOT, timeout=170, stdin=subprocess.DEVNULL)
    zahl = int(re.search(r"(\d+) tests? collected", res.stdout).group(1))
    assert int(m.group(1)) == zahl


def test_readme_nennt_repo_und_app_adresse_und_keine_verbotenen_woerter():
    assert "github.com/sebastianhanisch-net/baum-isomorphie-demo" in README and "sebastianhanisch-baum-isomorphie-demo" in README
    for text in (README, APP):
        low = text.lower()
        for verboten in ("trägt", "tragen", "schwanz", "saatwert", "geplant"):
            assert verboten not in low, verboten
    assert "Zufalls-Seed" in README and "dieselbe Gestalt" in README


def test_readme_nennt_die_zaehlweisen_und_was_nicht_gemessen_ist():
    for text in ("beschriftet", "unbeschriftet", "gleichverteilt beschriftet", "Tiefensuche", "unbeschriftet gleichgewichtete", "Wanduhrzeit"):
        assert text in README, text
    assert "nicht gemessen" in README and "keine Beratung" in README
