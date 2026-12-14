"""Verdikte: reine Funktionen `verdict_*(...) -> (Art, Text)`. Jede Art kommt vor; die Texte nennen Zählweise, Einheit und Voraussetzung und gelten in jeder Reglerstellung."""

import dataclasses
import re

import pytest

import bim_constants as C
import bim_evaluation as EV
import bim_tabellen as T


def werkstatt(beispiel, wurzel=C.WURZELN[0], seed=C.DEFAULT_SEED):
    return EV.analyse_werkstatt(beispiel, wurzel, seed)


# ---------------------------------------------------------------------------------------------------------------------------------- Werkstatt

def test_werkstatt_standard_gleiche_gestalt_mit_dem_zentrum():
    w = werkstatt(C.BEISPIELE[0])
    kind, text = EV.verdict_werkstatt(w)
    assert kind == "success" and "Dieselbe Gestalt" in text and "mit dem Zentrum als Wurzel" in text
    assert w.iso and w.form_gleich and w.aut1 == 2 and w.form1 == "((()())(())())"


def test_werkstatt_wurzel_knoten_0_zeigt_die_falle_bei_den_zwei_pfaden():
    w = werkstatt(C.BEISPIELE[2], "Knoten 0")
    kind, text = EV.verdict_werkstatt(w)
    assert kind == "warning" and "Falle" in text and "Knoten 0" in text and "Zentrum" in text
    assert (w.form1, w.form2) == ("(((())))", "((())())") and w.iso


def test_werkstatt_zwei_zentren_mit_zentrum_als_wurzel_gleich():
    w = werkstatt(C.BEISPIELE[2])
    assert EV.verdict_werkstatt(w)[0] == "success" and w.form1 == w.form2 == "(())|(())" and len(w.zentren1) == 2


def test_werkstatt_gleiche_gradfolge_nicht_isomorph():
    w = werkstatt(C.BEISPIELE[1])
    kind, text = EV.verdict_werkstatt(w)
    assert kind == "success" and "Gleiche Gradfolge" in text and "nicht dieselbe Gestalt" in text and w.gradfolge_gleich and not w.iso
    assert w.kanon1 != w.kanon2 and w.permutation == (False, 5040)


def test_werkstatt_zufallsbaum_mit_kopie_und_wurzel_knoten_0_ist_hier_die_falle():
    w = werkstatt(C.BEISPIELE[3], "Knoten 0")
    assert w.n1 == w.n2 == C.N_ZUFALLSBAUM and w.iso and EV.verdict_werkstatt(w)[0] == "warning" and w.permutation is None
    assert EV.verdict_werkstatt(werkstatt(C.BEISPIELE[3]))[0] == "success"


@pytest.mark.parametrize("seed", [0, 1, 2, 35, 999999])
def test_werkstatt_zufallspaar_mit_gleicher_gradfolge_ist_nie_isomorph(seed):
    w = werkstatt(C.BEISPIELE[4], seed=seed)
    assert w.gradfolge_gleich and not w.iso and w.kanon1 != w.kanon2
    assert EV.verdict_werkstatt(w)[0] == "success"


def test_werkstatt_verschiedene_knotenzahl_und_verschiedene_gradfolge_sind_info():
    w = werkstatt(C.BEISPIELE[0])
    kind, text = EV.verdict_werkstatt(dataclasses.replace(w, n2=8))
    assert kind == "info" and "Verschiedene Knotenzahlen" in text
    kind, text = EV.verdict_werkstatt(dataclasses.replace(w, iso=False, form_gleich=False, gradfolge_gleich=False))
    assert kind == "info" and "Gradfolgen sind verschieden" in text


def test_werkstatt_wurzelwahl_blatt_und_knoten_3_sind_gueltig_und_zeigen_die_wurzel():
    for wurzel in C.WURZELN:
        w = werkstatt(C.BEISPIELE[0], wurzel)
        assert EV.verdict_werkstatt(w)[0] in ("success", "warning")
        if wurzel == C.WURZELN[3]:
            assert w.w1 == 1                                                   # B7: Blatt mit der kleinsten Nummer ist x = 1
        if wurzel == C.WURZELN[2]:
            assert w.w1 == 3


def test_automorphismen_text_nennt_die_beschrifteten_baeume_n_fakultaet_durch_aut():
    text = EV.verdict_automorphismen(werkstatt(C.BEISPIELE[0]))
    assert "|Aut| = 2" in text and "2.520" in text
    assert "keine Symmetrie" in EV.verdict_automorphismen(dataclasses.replace(werkstatt(C.BEISPIELE[0]), aut1=1, n1=3))


def test_falle_verdikt_warnung_mit_den_zahlen_und_fehler_bei_zentrum_abweichung():
    zeilen = [{"n": 10, "paare": 300, "falsch_knoten0": 264, "falsch_zentrum": 0}, {"n": 50, "paare": 300, "falsch_knoten0": 293, "falsch_zentrum": 0}]
    kind, text = EV.verdict_falle(zeilen)
    assert kind == "warning" and "264 von 300" in text and "n = 50: 293 von 300" in text and "fälschlich für verschieden" in text
    kind, text = EV.verdict_falle([dict(zeilen[0], falsch_zentrum=2)])
    assert kind == "error" and "FEHLER" in text


def test_falle_live_zentrum_nie_falsch_knoten0_fast_immer():
    for n in C.FALLE_N:
        z = EV.wurzel_falle(n, C.DEFAULT_SEED)
        assert z["falsch_zentrum"] == 0 and z["falsch_knoten0"] > 0.7 * z["paare"] and z["paare"] == C.FALLE_PAARE


# ---------------------------------------------------------------------------------------------------------------------------------- Zählen

def test_zaehlen_verdikt_n_10_nennt_beide_wege_und_beide_zaehlweisen():
    kind, text = EV.verdict_zaehlen(EV.analyse_zaehlen(10))
    assert kind == "success" and "106 Gestalten" in text and "Otter" in text and "beschriftet" in text and "unbeschriftet" in text and "100.000.000" in text


def test_zaehlen_verdikt_n_6_sagt_keine_asymmetrische_und_n_20_nur_otter():
    assert "keine asymmetrische" in EV.verdict_zaehlen(EV.analyse_zaehlen(6))[1]
    text = EV.verdict_zaehlen(EV.analyse_zaehlen(20))[1]
    assert "aufgezählt sind nur n ≤ 14" in text and "823.065" in text


def test_zaehlen_verdikt_abweichung_waere_ein_fehler():
    a = EV.analyse_zaehlen(8)
    zeilen = [dict(z) for z in a["zeilen"]]
    zeilen[-1]["aufgezaehlt"] = 22
    kind, text = EV.verdict_zaehlen({"n": 8, "zeilen": zeilen})
    assert kind == "error" and "FEHLER" in text


def test_zaehlen_n_13_und_14_kommen_aus_der_eingefrorenen_aufzaehlung():
    z = EV.analyse_zaehlen(14)["zeilen"][-1]
    assert z["aufzaehlung_quelle"] == "eingefroren" and z["aufgezaehlt"] == z["gestalten"] == 3159


# ---------------------------------------------------------------------------------------------------------------------------------- Symmetrie

def test_symmetrie_verdikt_n_2_ist_info_ohne_vergleich_und_n_6_sagt_anteil_1():
    kind, text = EV.verdict_symmetrie(EV.analyse_symmetrie(2, 1))
    assert kind == "info" and "nur eine Gestalt" in text
    kind, text = EV.verdict_symmetrie(EV.analyse_symmetrie(6, 1))
    assert kind == "info" and "Anteil ist 1" in text and "n − 1 = 5" in text


def test_symmetrie_verdikt_n_9_nennt_beide_zaehlweisen_und_das_sinken():
    kind, text = EV.verdict_symmetrie(EV.analyse_symmetrie(9, 35))
    assert kind in ("success", "warning")
    assert "0,772" in text and "0,846" in text and "0,936" in text and "0,957" in text
    assert text.count("sinkt") == 2 and "nicht bei jedem n" in text and "beschriftet" in text and "unbeschriftet" in text


def test_symmetrie_verdikt_n_18_beide_steigen_ohne_warnsatz():
    kind, text = EV.verdict_symmetrie(EV.analyse_symmetrie(18, 35))
    assert text.count("steigt") == 2 and "nicht bei jedem n" not in text and "0,829" in text and "0,974" in text


def test_symmetrie_verdikt_warnung_bei_grosser_abweichung_der_stichprobe():
    a = dict(EV.analyse_symmetrie(18, 35), z=5.0)
    assert EV.verdict_symmetrie(a)[0] == "warning"


@pytest.mark.parametrize("n", [31, 60, 100])
def test_symmetrie_grosse_n_kommen_aus_der_tabelle_und_die_stichprobe_passt(n):
    a = EV.analyse_symmetrie(n, 7)
    assert a["quelle"] == "eingefroren" and abs(a["z"]) < C.Z_SCHWELLE and EV.verdict_symmetrie(a)[0] == "success"


# ---------------------------------------------------------------------------------------------------------------------------------- Kosten

def test_kosten_ungueltige_und_leere_zellen_sind_info():
    a = EV.analyse_kosten("Spinne", C.PAARTYPEN[0], 8, 1)
    assert a["art"] == "ungueltig" and EV.verdict_kosten(a)[0] == "info" and "n ≥ 16" in EV.verdict_kosten(a)[1]
    a = EV.analyse_kosten("Pfad", C.PAARTYPEN[1], 64, 1)
    kind, text = EV.verdict_kosten(a)
    assert a["art"] == "keine_zweite_gestalt" and kind == "info" and "nur isomorphe Paare" in text


def test_kosten_zufall_n_64_live_ist_info_mit_medianen_und_ohne_zwei_nachkommastellen():
    a = EV.analyse_kosten("Zufall", C.PAARTYPEN[0], 64, C.DEFAULT_SEED)
    kind, text = EV.verdict_kosten(a)
    assert a["art"] == "live" and kind == "info" and "Median" in text and "Größenordnung" in text
    assert not re.search(r"\d,\d\d\b", text.replace("200.000", ""))              # keine Verhältnisse mit zwei Nachkommastellen zwischen verschiedenen Schrittarten


def test_kosten_spinne_nicht_isomorph_n_64_warnt_und_nennt_die_untergrenze():
    a = EV.analyse_kosten("Spinne", C.PAARTYPEN[1], 64, C.DEFAULT_SEED)
    kind, text = EV.verdict_kosten(a)
    assert kind == "warning" and "mindestens" in text and "Untergrenzen" in text and "Grenze erreicht" in text
    tab = EV.kosten_tabelle(a["zelle"])
    assert tab[0]["Verfahren"] == "AHU" and any("≥" in z["Mittel"] for z in tab[1:])


def test_kosten_n_1024_kommt_aus_der_eingefrorenen_tabelle_und_hat_dieselbe_zelle_wie_reihe_1():
    a = EV.analyse_kosten("Zufall", C.PAARTYPEN[0], 1024, 999)
    assert a["art"] == "eingefroren" and a["zelle"] is a["reihe1"] and EV.verdict_kosten(a)[0] == "warning"
    assert EV.analyse_kosten("Zufall", C.PAARTYPEN[0], 1024, 5)["zelle"] == a["zelle"]       # unabhängig vom Zufalls-Seed


def test_kosten_n_8_zeigt_die_permutationen_nur_bei_n_bis_8():
    a = EV.analyse_kosten("Zufall", C.PAARTYPEN[0], 8, 3)
    assert a["zelle"]["perm"]["paare"] == C.PERMUTIEREN_PAARE
    assert "perm" not in EV.analyse_kosten("Zufall", C.PAARTYPEN[0], 16, 3)["zelle"]


def test_reihen_vergleich_hat_live_und_beide_messreihen():
    a = EV.analyse_kosten("Raupe", C.PAARTYPEN[0], 64, 5)
    z = EV.reihen_vergleich(a)
    assert [r["Verfahren"] for r in z][0] == "AHU" and len(z) == 4
    assert {"live", "Messreihe 1 (eingefroren)", "Messreihe 2 (eingefroren)"} <= set(z[0])
    z2 = EV.reihen_vergleich(EV.analyse_kosten("Raupe", C.PAARTYPEN[0], 1024, 5))
    assert "live" not in z2[0]


def test_kosten_reihen_fuer_das_diagramm_haben_beide_messreihen_je_n():
    r = EV.kosten_reihen("Zufall", C.PAARTYPEN[0])
    assert [p[0] for p in r[1]["AHU"]] == list(C.N_KOSTEN_OPTIONEN) == [p[0] for p in r[2]["B3"]]
    assert [p[0] for p in EV.kosten_reihen("Spinne", C.PAARTYPEN[1])[1]["AHU"]][0] == 13


# ---------------------------------------------------------------------------------------------------------------------------------- Härtefall

def test_haerte_gabel_k_10_warnt_mit_untergrenze_und_nennt_ausbau_und_gegenlage():
    kind, text = EV.verdict_haerte(EV.analyse_haerte("Gabel", 10))
    assert kind == "warning" and re.search(r"≥ \d", text) and "Breitensuche" in text and "B1 bis B3" in text and "ein gebautes Paar" in text
    assert "AHU: " in text and "Kopie von T1" in text and "Tiefensuche" in text


def test_haerte_kleines_k_ist_info_ohne_grenze():
    kind, text = EV.verdict_haerte(EV.analyse_haerte("Gabel", 4))
    assert kind == "info" and not re.search(r"≥ \d", text)


def test_haerte_spinne_b3_waechst_aber_ahu_nicht():
    a9 = EV.analyse_haerte("Spinne", 9)
    s = a9["live"]["stufen"]
    assert s["B3"]["schritte"] > 5000 and a9["live"]["ahu"] < 400 and EV.verdict_haerte(a9)[0] == "warning"


def test_haerte_live_stimmt_mit_der_tabelle_ueberein_wo_die_grenze_nicht_erreicht_ist():
    for typ in C.TYPEN_HAERTE:
        for k in range(C.K_MIN, C.K_MAX + 1):
            a = EV.analyse_haerte(typ, k)
            for s, v in a["live"]["stufen"].items():
                f = a["frozen"]["stufen"][s]
                if v["ergebnis"] is not None:
                    assert v["schritte"] == f["schritte"] and f["ergebnis"] is False and v["ebene1"] == f["ebene1"], (typ, k, s)
            assert a["live"]["ahu"] == a["frozen"]["ahu"]


def test_haerte_tabelle_hat_alle_k_und_grenzen_markiert():
    z = EV.haerte_tabelle("Gabel")
    assert [r["k"] for r in z] == list(range(C.K_MIN, C.K_MAX + 1))
    assert z[0]["B1 Grenze"] is False and z[-1]["B1 Grenze"] is True
    assert T.haerte_zeile("Spinne", 12)["stufen"]["B3"]["ergebnis"] is False                    # B3 erreicht auch bei k = 12 die Grenze 3.000.000 noch nicht


def test_zahlenformat_deutsch():
    assert EV.dz(1234.567, 2) == "1.234,57" and EV.ganz(1296) == "1.296" and EV.prozent(0.5) == "50,0 %"
