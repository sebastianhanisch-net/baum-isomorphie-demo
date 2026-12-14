"""Algorithmen in kleinen Einheiten, jede an einem Handbeispiel (DEMO-PLAYBOOK §1b): Kanonform, |Aut|, AHU-Zählregel, Permutieren, Backtracking (Stufen, Grenze, Ebene 1)."""

import math

import pytest

from bim_algorithm import (
    STUFEN,
    ahu_paar,
    automorphismen,
    bt_paar,
    hat_symmetrie,
    kanonform,
    neuer_zaehler,
    permutieren,
    sortiere_zaehlend,
    wurzel_form,
)
from bim_rng import SplitMix64
from bim_trees import adj_aus_kanten, gabel, pfad, spinne, spinne_beine_t1, spinne_beine_t2, stern, umbenennen, zufallsbaum
from conftest import B7_FORM, B7_KANTEN, P4_ANDERS_KANTEN, P4_KANTEN


def test_h5_kanonform_von_b7_und_automorphismen(b7):
    assert kanonform(b7) == B7_FORM
    assert wurzel_form(b7, 0) == B7_FORM
    assert automorphismen(b7) == 2 and math.factorial(7) // 2 == 2520
    assert wurzel_form(b7, 1) != B7_FORM                                   # Wurzel an einem Blatt: andere Form (Wurzelwahl zählt)


def test_h5_umbenannte_kopie_hat_dieselbe_kanonform(b7):
    perm = [3, 5, 0, 6, 1, 4, 2]
    kopie = adj_aus_kanten(7, [(perm[u], perm[v]) for u, v in B7_KANTEN])
    assert kanonform(kopie) == B7_FORM


def test_h5_zwei_zentren_pfad_aus_vier_knoten_und_die_wurzelfalle():
    p4, p4b = adj_aus_kanten(4, P4_KANTEN), adj_aus_kanten(4, P4_ANDERS_KANTEN)
    assert kanonform(p4) == "(())|(())" == kanonform(p4b) and automorphismen(p4) == 2
    assert wurzel_form(p4, 0) == "(((())))" and wurzel_form(p4b, 0) == "((())())"      # Wurzel Knoten 0 trennt isomorphe Pfade
    assert ahu_paar(p4, p4b)[0] is True


def test_h6_die_sechs_freien_baeume_mit_6_knoten_von_hand():
    sechs = {
        "Pfad": [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)],
        "Stern": [(0, i) for i in range(1, 6)],
        "Spinne (1,1,3)": [(0, 1), (0, 2), (0, 3), (3, 4), (4, 5)],
        "Spinne (1,2,2)": [(0, 1), (0, 2), (2, 3), (0, 4), (4, 5)],
        "Doppelstern (3,3)": [(0, 1), (0, 2), (0, 3), (3, 4), (3, 5)],
        "Stern mit verlängerter Kante": [(0, 1), (0, 2), (0, 3), (0, 4), (4, 5)],
    }
    formen = {n: kanonform(adj_aus_kanten(6, k)) for n, k in sechs.items()}
    assert len(set(formen.values())) == 6
    aut = sorted(automorphismen(adj_aus_kanten(6, k)) for k in sechs.values())
    assert aut == [2, 2, 2, 6, 8, 120]
    assert sorted(math.factorial(6) // a for a in aut) == [6, 90, 120, 360, 360, 360]


def test_h7_permutieren_findet_die_achte_von_24():
    p4, p4b = adj_aus_kanten(4, P4_KANTEN), adj_aus_kanten(4, P4_ANDERS_KANTEN)
    assert permutieren(p4, p4b) == (True, 8)
    assert permutieren(adj_aus_kanten(4, P4_KANTEN), adj_aus_kanten(4, [(0, 1), (0, 2), (0, 3)])) == (False, 24)
    with pytest.raises(ValueError):
        permutieren(pfad(10), pfad(10))                                  # n! wächst: 10! Möglichkeiten sind nicht vorgesehen
    assert math.factorial(9) == 362880 and math.factorial(20) == 2432902008176640000


def test_h8_sortieren_zaehlt_vergleiche_der_einfuegesortierung():
    z = neuer_zaehler()
    assert sortiere_zaehlend([3, 1, 2], z) == [1, 2, 3] and z["cmp"] == 3
    z = neuer_zaehler()
    assert sortiere_zaehlend([1, 2, 3, 4], z) == [1, 2, 3, 4] and z["cmp"] == 3    # sortierte Liste der Länge m: m - 1 Vergleiche
    z = neuer_zaehler()
    assert sortiere_zaehlend([7], z) == [7] and sortiere_zaehlend([], z) == [] and z["cmp"] == 0
    z = neuer_zaehler()
    sortiere_zaehlend([2, 1, 2, 1], z)
    assert z["cmp"] == 5


@pytest.mark.parametrize("name,adj,schritte,zaehler", [
    ("P5", pfad(5), 14, {"peel": 4, "read": 4, "cmp": 1, "dict": 5}),
    ("K1,4", stern(5), 16, {"peel": 4, "read": 4, "cmp": 3, "dict": 5}),
    ("P4", pfad(4), 8, {"peel": 2, "read": 2, "cmp": 0, "dict": 4}),
])
def test_h8_ahu_schritte_nach_der_zaehlregel_von_hand(name, adj, schritte, zaehler):
    iso, gesamt, z = ahu_paar(adj, adj)
    assert iso is True
    assert gesamt == 2 * schritte                                          # beide Bäume gleich: doppelt
    assert z == {k: 2 * v for k, v in zaehler.items()}


def test_h8_p4_hat_ein_etikett_je_haelfte_und_ein_woerterbuch():
    iso, gesamt, z = ahu_paar(pfad(4), pfad(4))
    assert z["dict"] == 8 and z["read"] == 4


def test_hat_symmetrie_gleich_aut_groesser_eins_fuer_alle_baeume_bis_n_9():
    from bim_zaehlen import adj_aus_wurzelbaum, wurzelbaeume_bis
    for n in range(1, 10):
        for form in wurzelbaeume_bis(n)[n]:
            adj = adj_aus_wurzelbaum(form)
            assert hat_symmetrie(adj) == (automorphismen(adj) > 1)


def test_automorphismen_kleiner_beispiele():
    assert automorphismen(stern(5)) == 24 and automorphismen(pfad(5)) == 2 and automorphismen(pfad(1)) == 1 and automorphismen(pfad(2)) == 2
    assert automorphismen(adj_aus_kanten(7, [(0, 1), (0, 2), (2, 3), (0, 4), (4, 5), (4, 6)])) == 2


# ---------------------------------------------------------------------------------------------------------------------------------- Backtracking

def test_stufen_stimmen_mit_ahu_auf_zufallspaaren_ueberein():
    rng = SplitMix64(31)
    for n in (2, 3, 5, 8, 13, 30, 70):
        for _ in range(10):
            _, a = zufallsbaum(rng, n)
            b = umbenennen(a, rng)
            _, c = zufallsbaum(rng, n)
            for x, y in ((a, b), (a, c)):
                erwartet = ahu_paar(x, y)[0]
                for s in STUFEN:
                    assert bt_paar(x, y, s, 10**6)[0] is erwartet, (n, s)


def test_unterschiedliche_knotenzahl_und_gradfolge_kosten_wenig():
    r, schritte, _ = bt_paar(pfad(5), pfad(6), "B1", 100)
    assert r is False and schritte == 0
    r, schritte, z = bt_paar(pfad(5), stern(5), "B1", 100)
    assert r is False and schritte == 5 and z["free"] == 0                 # nur die Vorprüfung der Gradfolge (n Schritte)
    with pytest.raises(ValueError):
        bt_paar(pfad(3), pfad(3), "B9", 10)


def test_grenze_liefert_none_und_eine_untergrenze():
    a, b = spinne(spinne_beine_t1(9, 4)), spinne(spinne_beine_t2(9, 4))
    r, schritte, z = bt_paar(a, b, "B1", 1000)
    assert r is None and z["free"] == 1001 and schritte >= 1000


@pytest.mark.parametrize("k", [4, 5, 6, 7])
def test_h10_gabel_ebene_1_hat_k_fakultaet_vollstaendige_zuordnungen_unter_b2_und_b3(k):
    a, b = gabel(k, 3, False), gabel(k, 3, True)
    for s in ("B2", "B3"):
        r, _, z = bt_paar(a, b, s, 10**7)
        assert r is False and z["ebene1"] == math.factorial(k), s
    rng = SplitMix64(k)
    a2, b2 = umbenennen(a, rng), umbenennen(b, rng)                        # unabhängig von den Knotennamen
    assert bt_paar(a2, b2, "B2", 10**7)[2]["ebene1"] == math.factorial(k)


def test_b3_filter_hilft_bei_der_gabel_nicht_aber_bei_der_spinne():
    a, b = spinne(spinne_beine_t1(7, 4)), spinne(spinne_beine_t2(7, 4))
    s = {x: bt_paar(a, b, x, 10**7)[1] for x in STUFEN}
    assert s["B3"] * 20 < s["B2"] and s["B3"] * 20 < s["B1"]
    g, h = gabel(6, 3, False), gabel(6, 3, True)
    sg = {x: bt_paar(g, h, x, 10**7)[1] for x in STUFEN}
    assert sg["B3"] >= sg["B2"]                                              # Größen- und Höhenfilter unterscheidet die Gabel erst nach den k! Zuordnungen


def test_belegte_kandidaten_werden_nicht_als_schritte_gezaehlt():
    iso, _, z = bt_paar(pfad(30), pfad(30), "B1", 10**6)
    assert iso is True and z["scan"] >= z["free"] > 0
