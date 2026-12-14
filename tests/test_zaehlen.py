"""Zählen: Aufzählung aller Gestalten, Otter-Formel, asymmetrische Gestalten aus erzeugenden Funktionen, Cayley-Summe, Anteile mit Symmetrie in beiden Zählweisen."""

import math
from fractions import Fraction

import pytest

import bim_constants as C
import bim_zaehlen as Z
from bim_algorithm import automorphismen
from bim_trees import gradfolge


def test_otter_stimmt_mit_der_aufzaehlung_bis_n_14_und_der_literaturliste_bis_20():
    t = Z.freie_baeume_zahlen(20)
    assert tuple(t[1:]) == C.T_LIT
    for n in range(1, 15):
        assert len(Z.gestalten_aufzaehlen(n)) == t[n], n


def test_wurzelbaeume_euler_transformation_gegen_aufzaehlung_und_literatur():
    r = Z.wurzelbaeume_zahlen(14)
    assert tuple(r[1:]) == C.R_LIT
    for n in range(1, 13):
        assert len(Z.wurzelbaeume_bis(n)[n]) == r[n]


def test_t_30_aus_der_literatur():
    assert Z.freie_baeume_zahlen(30)[30] == C.T30_LIT == 14830871802


def test_asymmetrische_gestalten_erzeugende_funktionen_gegen_aufzaehlung_und_literatur():
    a = Z.asymmetrische_freie_zahlen(20)
    assert tuple(a[1:]) == C.A_LIT
    for n in range(1, 15):
        assert sum(1 for v in Z.gestalten_aufzaehlen(n).values() if v == 1) == a[n], n


def test_cayley_summe_ueber_die_gestalten_n_fakultaet_durch_aut():
    for n in range(2, 15):
        assert sum(Fraction(math.factorial(n), v) for v in Z.gestalten_aufzaehlen(n).values()) == Z.cayley(n)


def test_mittel_von_1_durch_aut_ist_n_hoch_n_minus_2_durch_n_fakultaet_t():
    for n in range(2, 13):
        g = Z.gestalten_aufzaehlen(n)
        mittel = sum(Fraction(1, v) for v in g.values()) / len(g)
        assert mittel == Fraction(n ** (n - 2), math.factorial(n) * len(g))


def test_bis_n_6_hat_jede_gestalt_eine_symmetrie():
    for n in range(2, 7):
        assert all(v > 1 for v in Z.gestalten_aufzaehlen(n).values())
        assert Z.anteil_beschriftet_mit_symmetrie(n) == 1 and Z.anteil_unbeschriftet_mit_symmetrie(n) == 1
    assert Z.asymmetrische_freie_zahlen(7)[7] == 1


def test_anteile_exakte_werte_und_wo_sie_sinken():
    assert round(float(Z.anteil_beschriftet_mit_symmetrie(7)), 4) == 0.7001
    assert round(float(Z.anteil_beschriftet_mit_symmetrie(8)), 4) == 0.8462
    assert round(float(Z.anteil_beschriftet_mit_symmetrie(9)), 4) == 0.7724
    assert round(float(Z.anteil_beschriftet_mit_symmetrie(18)), 4) == 0.829
    assert round(float(Z.anteil_unbeschriftet_mit_symmetrie(18)), 4) == 0.9738
    b = {n: Z.anteil_beschriftet_mit_symmetrie(n) for n in range(7, 33)}
    u = {n: Z.anteil_unbeschriftet_mit_symmetrie(n) for n in range(7, 33)}
    assert [n for n in range(8, 33) if b[n] < b[n - 1]] == [9, 11, 13]               # beschriftet sinkt nur bei n = 9, 11, 13
    assert [n for n in range(8, 33) if u[n] < u[n - 1]] == [9, 11]                   # unbeschriftet sinkt bei n = 9 und 11, steigt ab 12 (n = 12 gegen 11: steigt)
    assert all(b[n] < u[n] for n in range(7, 33))                                    # der unbeschriftete Anteil liegt über dem beschrifteten


def test_beschriftete_je_gestalt_ist_n_fakultaet_durch_aut(b7):
    assert Z.beschriftete_je_gestalt(7, automorphismen(b7)) == 2520


def test_aufzaehlung_n_7_und_8_hat_je_genau_eine_asymmetrische_gestalt():
    assert len(Z.gestalten_aufzaehlen(8)) == 23 and sorted(Z.gestalten_aufzaehlen(8).values())[0] == 1
    assert sum(1 for v in Z.gestalten_aufzaehlen(8).values() if v == 1) == 1 and sum(1 for v in Z.gestalten_aufzaehlen(7).values() if v == 1) == 1

def test_wurzelbaum_zu_adjazenz_hat_n_minus_1_kanten():
    for n in (1, 5, 9):
        for form in Z.wurzelbaeume_bis(n)[n][:20]:
            adj = Z.adj_aus_wurzelbaum(form)
            assert len(adj) == n and sum(len(a) for a in adj) == 2 * (n - 1)
            assert gradfolge(adj)[0] >= 1 or n == 1


@pytest.mark.parametrize("n", [20, 31, 60])
def test_erzeugende_funktionen_exakt_fuer_groessere_n_gegen_t_und_ganzzahligkeit(n):
    a = Z.asymmetrische_freie_zahlen(n)
    t = Z.freie_baeume_zahlen(n)
    assert 0 < a[n] < t[n] and t[n] * 1 > a[n]
    assert Z.anteil_unbeschriftet_mit_symmetrie(n) == 1 - Fraction(a[n], t[n])
