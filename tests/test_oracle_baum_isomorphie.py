"""Orakel-Tests: unabhängige Referenzen für die Isomorphie (DEMO-PLAYBOOK §12, ORACLE-PLAYBOOK §2).

Referenzen: (1) Probieren aller Umbenennungen, im Test selbst geschrieben (nicht `bim_algorithm.permutieren`); (2) Aufzählung aller beschrifteten Bäume über den Prüfer-Code und
Gruppieren nach der kleinsten Kantenmenge über alle Umbenennungen; (3) networkx (nur Gegenprobe, `importorskip`); (4) die Literaturlisten t(n) und a(n).
Ein absichtlich eingebauter Fehler muss gefunden werden: die Wurzel am Knoten 0 und eine Kanonform ohne Sortieren der Kinder."""

import itertools
import math

import pytest

import bim_constants as C
import bim_zaehlen as Z
from bim_algorithm import STUFEN, ahu_paar, bt_paar, kanonform, wurzel_form
from bim_rng import SplitMix64
from bim_trees import adj_aus_kanten, gabel, gradfolge, pruefer_decode, spinne, spinne_beine_t1, spinne_beine_t2, umbenennen, zufallscode, zufallsbaum


def probieren(adj1, adj2):
    """Referenz: gibt es eine Umbenennung, die alle Kanten von T1 auf Kanten von T2 abbildet? (nur n <= 8)"""
    n = len(adj1)
    if n != len(adj2):
        return False
    k2 = {frozenset((u, w)) for u in range(n) for w in adj2[u]}
    k1 = [(u, w) for u in range(n) for w in adj1[u] if u < w]
    return any(all(frozenset((p[u], p[w])) in k2 for u, w in k1) for p in itertools.permutations(range(n)))


def zufallspaar(rng, n, iso):
    code = zufallscode(rng, n)
    a = adj_aus_kanten(n, pruefer_decode(code, n))
    if iso:
        return a, umbenennen(a, rng)
    c2 = list(code)
    rng.shuffle(c2)
    return a, adj_aus_kanten(n, pruefer_decode(c2, n))


def test_ahu_und_kanonform_gegen_alle_umbenennungen_n_bis_8():
    rng = SplitMix64(11)
    geprueft = {True: 0, False: 0}
    for n in range(2, 9):
        for _ in range(40):
            for iso in (True, False):
                a, b = zufallspaar(rng, n, iso)
                erwartet = probieren(a, b)
                assert ahu_paar(a, b)[0] is erwartet, (n, iso)
                assert (kanonform(a) == kanonform(b)) is erwartet
                geprueft[erwartet] += 1
    assert geprueft[True] >= 200 and geprueft[False] >= 50                     # beide Antworten kommen genug oft vor


def test_backtracking_stufen_gegen_alle_umbenennungen_n_bis_8():
    rng = SplitMix64(12)
    for n in range(2, 9):
        for _ in range(30):
            for iso in (True, False):
                a, b = zufallspaar(rng, n, iso)
                erwartet = probieren(a, b)
                for s in STUFEN:
                    assert bt_paar(a, b, s, 10**7)[0] is erwartet, (n, iso, s)


def test_stufen_gegen_ahu_auf_ueber_200_zufallspaaren_bis_n_80_und_den_haertefaellen():
    rng = SplitMix64(13)
    anzahl = 0
    for n in (10, 20, 40, 80):
        for _ in range(30):
            for iso in (True, False):
                a, b = zufallspaar(rng, n, iso)
                erwartet = ahu_paar(a, b)[0]
                assert erwartet or not iso                                       # eine umbenannte Kopie wird immer erkannt
                for s in STUFEN:
                    assert bt_paar(a, b, s, 10**7)[0] is erwartet
                anzahl += 1
    assert anzahl >= 200
    g1, g2 = gabel(4, 3, False), gabel(4, 3, True)
    s1, s2 = spinne(spinne_beine_t1(5, 4)), spinne(spinne_beine_t2(5, 4))
    for x, y in ((g1, g2), (s1, s2)):
        assert ahu_paar(x, y)[0] is False and all(bt_paar(x, y, s, 10**7)[0] is False for s in STUFEN)
        k = umbenennen(x, rng)
        assert ahu_paar(x, k)[0] is True and all(bt_paar(x, k, s, 10**7)[0] is True for s in STUFEN)


def test_gestalten_zaehlen_n_bis_6_durch_gruppieren_aller_beschrifteten_baeume_nach_kleinster_kantenmenge():
    """Unabhängig von jeder Kanonform: Klasse = kleinste Kantenmenge über alle Umbenennungen; Zahl der Klassen und Klassengrößen n!/|Aut| stimmen mit der Rechnung."""
    for n in range(2, 7):
        klassen = {}
        for code in itertools.product(range(n), repeat=n - 2):
            kanten = [tuple(sorted(e)) for e in pruefer_decode(code, n)]
            kleinste = min(tuple(sorted(tuple(sorted((p[u], p[w]))) for u, w in kanten)) for p in itertools.permutations(range(n)))
            klassen[kleinste] = klassen.get(kleinste, 0) + 1
        assert len(klassen) == Z.freie_baeume_zahlen(n)[n], n
        assert sorted(klassen.values()) == sorted(math.factorial(n) // a for a in Z.gestalten_aufzaehlen(n).values()), n
        assert sum(klassen.values()) == Z.cayley(n)


def test_networkx_gegenprobe_zaehlung_und_isomorphie():
    nx = pytest.importorskip("networkx")
    for n in range(1, 13):
        assert sum(1 for _ in nx.nonisomorphic_trees(n)) == Z.freie_baeume_zahlen(n)[n] == C.T_LIT[n - 1]
    rng = SplitMix64(14)
    for n in (6, 12, 30):
        for iso in (True, False):
            for _ in range(15):
                a, b = zufallspaar(rng, n, iso)
                ga, gb = nx.Graph(), nx.Graph()
                ga.add_nodes_from(range(n))
                gb.add_nodes_from(range(n))
                ga.add_edges_from((u, w) for u in range(n) for w in a[u])
                gb.add_edges_from((u, w) for u in range(n) for w in b[u])
                assert nx.is_isomorphic(ga, gb) is ahu_paar(a, b)[0]
                assert nx.is_isomorphic(ga, gb) is (kanonform(a) == kanonform(b))


def test_eingebauter_fehler_wurzel_an_knoten_0_wird_gefunden():
    """Die Wurzel am Knoten 0 erklärt isomorphe Paare für verschieden: mindestens ein Paar von 50 bei n = 10 muss auffallen (der Test würde den Fehler also finden)."""
    rng = SplitMix64(15)
    falsch = 0
    for _ in range(50):
        _, a = zufallsbaum(rng, 10)
        b = umbenennen(a, rng)
        falsch += int(wurzel_form(a, 0) != wurzel_form(b, 0))
        assert kanonform(a) == kanonform(b)                                     # Zentrum als Wurzel: nie
    assert falsch >= 1


def test_eingebauter_fehler_kanonform_ohne_sortieren_wird_gefunden():
    def form_unsortiert(adj, w, v=-1):
        return "(" + "".join(form_unsortiert(adj, c, w) for c in adj[w] if c != v) + ")"

    rng = SplitMix64(16)
    falsch = 0
    for _ in range(50):
        _, a = zufallsbaum(rng, 9)
        b = umbenennen(a, rng)
        assert probieren(a, b)
        falsch += int(form_unsortiert(a, 0) != form_unsortiert(b, 0))
    assert falsch >= 1


def test_verschiedene_gestalt_gleiche_gradfolge_wird_von_der_gradfolge_nicht_getrennt_aber_von_der_form():
    a = adj_aus_kanten(7, [(0, 1), (0, 2), (2, 3), (0, 4), (4, 5), (4, 6)])
    b = adj_aus_kanten(7, [(0, 1), (0, 2), (0, 3), (3, 4), (4, 5), (4, 6)])
    assert gradfolge(a) == gradfolge(b) and kanonform(a) != kanonform(b) and not probieren(a, b)
    assert ahu_paar(a, b)[0] is False and all(bt_paar(a, b, s, 10**6)[0] is False for s in STUFEN)
