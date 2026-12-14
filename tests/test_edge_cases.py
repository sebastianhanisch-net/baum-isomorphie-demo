"""Randfälle: n = 1, 2, 3, Stern und Pfad, verschiedene Größen, Nicht-Bäume, jede Zelle des Kosten-Rasters, jeder Härtefall, jede Tabellenzeile."""

import math

import pytest

import bim_constants as C
import bim_evaluation as EV
import bim_messung as M
import bim_tabellen as T
import bim_zaehlen as Z
from bim_algorithm import STUFEN, ahu_paar, automorphismen, bt_paar, hat_symmetrie, kanonform, permutieren
from bim_trees import adj_aus_kanten, ist_baum, pfad, stern, zentrum


def test_ein_knoten_und_zwei_knoten():
    one = [[]]
    assert kanonform(one) == "()" and automorphismen(one) == 1 and not hat_symmetrie(one) and zentrum(one) == [0]
    assert ahu_paar(one, one)[0] is True and all(bt_paar(one, one, s, 10)[0] is True for s in STUFEN) and permutieren(one, one) == (True, 1)
    two = adj_aus_kanten(2, [(0, 1)])
    assert kanonform(two) == "()|()" and automorphismen(two) == 2 and hat_symmetrie(two)
    assert ahu_paar(two, two)[0] is True and all(bt_paar(two, two, s, 10)[0] is True for s in STUFEN)


def test_drei_knoten_ist_immer_der_pfad_und_hat_ein_zentrum():
    p3 = pfad(3)
    assert zentrum(p3) == [1] and kanonform(p3) == "(()())" and automorphismen(p3) == 2
    assert ahu_paar(p3, adj_aus_kanten(3, [(2, 0), (0, 1)]))[0] is True


def test_verschiedene_knotenzahlen_sind_nie_isomorph_und_kosten_nichts():
    for s in STUFEN:
        assert bt_paar(pfad(4), pfad(5), s, 100)[:2] == (False, 0)
    assert permutieren(pfad(4), pfad(5)) == (False, 0)
    assert ahu_paar(pfad(4), pfad(5))[0] is False


def test_pfad_gegen_stern_gleicher_groesse_kostet_in_b1_nur_die_vorpruefung():
    for n in (4, 9, 33):
        r, schritte, z = bt_paar(pfad(n), stern(n), "B1", 100)
        assert r is False and schritte == n and z["free"] == 0
    assert ahu_paar(pfad(9), stern(9))[0] is False


def test_nichtbaeume_werden_erkannt():
    assert not ist_baum([[1], [0], [3], [2]]) and not ist_baum([]) and ist_baum(pfad(2))


def test_zaehlen_kleinste_n():
    z = EV.analyse_zaehlen(C.N_ZAEHL_MIN)["zeilen"]
    assert [r["n"] for r in z] == [1, 2] and z[1]["gestalten"] == 1 and z[1]["beschriftet"] == 1 and z[0]["asymmetrisch"] == 1
    assert EV.verdict_zaehlen(EV.analyse_zaehlen(2))[0] == "success"
    assert Z.freie_baeume_zahlen(2)[1:] == [1, 1] and Z.asymmetrische_freie_zahlen(2)[1:] == (1, 0)


def test_zaehlen_obere_grenze_ohne_aufzaehlung():
    a = EV.analyse_zaehlen(C.N_ZAEHL_MAX)["zeilen"][-1]
    assert a["gestalten"] == C.T30_LIT and a["aufgezaehlt"] is None and a["asymmetrisch"] == 62027433


@pytest.mark.parametrize("n", [2, 3, 7, 8, 30, 31, 100])
def test_symmetrie_randfaelle_laufen_und_sind_in_0_1(n):
    a = EV.analyse_symmetrie(n, 0)
    assert 0 <= a["besch"] <= 1 and 0 <= a["unbesch"] <= 1 and a["besch"] <= a["unbesch"]
    EV.verdict_symmetrie(a)


def test_kurve_symmetrie_deckt_den_ganzen_regler_ab():
    k = EV.kurve_symmetrie()
    assert k[0][0] == C.N_SYMM_MIN and k[-1][0] == C.N_SYMM_MAX and len(k) == C.N_SYMM_MAX - C.N_SYMM_MIN + 1
    assert all(0 <= b <= u <= 1 for _, b, u in k)


def test_tabelle_exakt_stimmt_mit_der_rechnung_bis_n_60_und_mit_den_literaturlisten():
    a = Z.asymmetrische_freie_zahlen(60)
    t = Z.freie_baeume_zahlen(60)
    for n in range(2, 61):
        assert T.exakte_zahlen(n) == (a[n], t[n]), n
    assert [T.exakte_zahlen(n)[1] for n in range(2, 21)] == list(C.T_LIT[1:])
    assert [T.exakte_zahlen(n)[0] for n in range(2, 21)] == list(C.A_LIT[1:])
    b, u = T.anteile_aus_tabelle(30)
    assert b == Z.anteil_beschriftet_mit_symmetrie(30) and u == Z.anteil_unbeschriftet_mit_symmetrie(30)


@pytest.mark.parametrize("familie", C.FAMILIEN)
@pytest.mark.parametrize("paartyp", C.PAARTYPEN)
def test_jede_zelle_des_rasters_laeuft_und_hat_ein_verdikt(familie, paartyp):
    for n in C.N_KOSTEN_OPTIONEN:
        a = EV.analyse_kosten(familie, paartyp, n, 3)
        kind, text = EV.verdict_kosten(a)
        assert kind in ("info", "warning") and text
        if a["art"] in ("live", "eingefroren"):
            z = a["zelle"]
            assert z["ergebnis_falsch"] == 0 and z["paare"] >= 3 and z["n_ist"] <= n
            assert T.hat_kosten_zelle(1, familie, paartyp, n) and T.hat_kosten_zelle(2, familie, paartyp, n)
        else:
            assert (familie == "Spinne" and n < 16) or (familie in ("Pfad", "Stern") and paartyp == C.PAARTYPEN[1])
            assert not T.hat_kosten_zelle(1, familie, paartyp, n)


def test_jede_tabellenzeile_des_rasters_hat_die_erwartete_paarzahl_und_keine_fehler():
    for z in T.lade()["kosten"]:
        assert z["ergebnis_falsch"] == 0 and z["paare"] + z["verworfen"] == z["paare_angefragt"]
        assert z["paare"] == z["paare_angefragt"] or (z["familie"] in ("Zufall", "Raupe") and z["paartyp"] == C.PAARTYPEN[1])
        for s in STUFEN:
            assert 0 <= z[s]["grenze"] <= z["paare"]
            if z[s]["grenze"] == 0:
                assert z[s]["max"] <= C.GRENZE_FREI
        assert (z["n"] == 8) == ("perm" in z)


def test_k_bereich_alle_haertefaelle_laufen_ahu_erkennt_nicht_isomorph_immer():
    for typ in C.TYPEN_HAERTE:
        for k in range(C.K_MIN, C.K_MAX + 1):
            h = EV.analyse_haerte(typ, k)["live"]
            assert h["ahu_iso"] is False and h["n"] == (9 * k + 1 if typ == "Gabel" else h["n"])
            assert all(v["ergebnis"] in (False, None) for v in h["stufen"].values())
            assert all(v["kopie_ergebnis"] in (True, None) for s, v in h["stufen"].items() if s in ("B1", "B3"))


def test_unbekannte_familie_und_typ_werfen():
    with pytest.raises(ValueError):
        M.haerte_paar("Kreis", 5)
    with pytest.raises(ValueError):
        M.paar("Kreis", 10, True, __import__("bim_rng").SplitMix64(1))
    with pytest.raises(ValueError):
        EV.beispiel_baeume("gibt es nicht", 1)
    with pytest.raises(ValueError):
        EV.wurzel_knoten([[1], [0]], "Knoten 77")


def test_wurzelwahl_auf_kleinen_baeumen_bleibt_im_bereich():
    p3 = pfad(3)
    assert EV.wurzel_knoten(p3, C.WURZELN[2]) == 2 and EV.wurzel_knoten(p3, C.WURZELN[3]) == 0 and EV.wurzel_knoten(p3, C.WURZELN[0]) is None


def test_fakultaet_und_cayley_konsistent():
    assert Z.cayley(1) == Z.cayley(2) == 1 and Z.cayley(10) == 10**8 and math.factorial(10) // 2 == 1814400
