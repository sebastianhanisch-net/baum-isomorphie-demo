"""Bäume: Prüfer-Decoder gegen die Handwerte aus H1 (nicht gegen eine Quelldatei einer anderen Demo), Zufallsbäume, Familien, Zentrum gegen die Durchmesser-Methode."""

import itertools
import math
from collections import Counter, deque

import pytest

from bim_algorithm import ahu_paar, automorphismen
from bim_rng import SplitMix64
from bim_trees import (
    adj_aus_kanten,
    blaetter,
    gabel,
    gradfolge,
    ist_baum,
    kanten_aus_adj,
    pfad,
    pruefer_decode,
    raupe,
    spinne,
    spinne_beine_t1,
    spinne_beine_t2,
    stern,
    umbenennen,
    umbenennen_mit,
    zentrum,
    zufallsbaum,
)
from conftest import H1_CODE, H1_KANTEN, H1_N


def kanten_menge(kanten):
    return {tuple(sorted(e)) for e in kanten}


def pruefer_encode(adj):
    """Unabhängige Fassung zum Zurückrechnen: n-2-mal das kleinste Blatt entfernen und seinen Nachbarn notieren (0-basiert)."""
    adj = [set(a) for a in adj]
    code = []
    for _ in range(len(adj) - 2):
        blatt = min(v for v in range(len(adj)) if len(adj[v]) == 1)
        nachbar = next(iter(adj[blatt]))
        code.append(nachbar)
        adj[nachbar].discard(blatt)
        adj[blatt].clear()
    return tuple(code)


def test_h1_prufer_code_gibt_den_handbaum():
    assert kanten_menge(pruefer_decode(H1_CODE, H1_N)) == kanten_menge(H1_KANTEN)
    adj = adj_aus_kanten(H1_N, pruefer_decode(H1_CODE, H1_N))
    assert gradfolge(adj) == [1, 1, 1, 1, 3, 3] and [len(a) for a in adj] == [1, 1, 3, 3, 1, 1]


def test_h1_zahlen_6_baeume_zum_gradvektor_90_codes_zur_gestalt_1296_baeume():
    alle = list(itertools.product(range(H1_N), repeat=H1_N - 2))
    assert len(alle) == 1296
    baeume = {frozenset(kanten_menge(pruefer_decode(c, H1_N))) for c in alle}
    assert len(baeume) == 1296                                           # n^(n-2) verschiedene Bäume: der Decoder ist injektiv
    ziel = [1, 1, 3, 3, 1, 1]
    zum_grad = {b for b in baeume if [sum(1 for e in b if v in e) for v in range(H1_N)] == ziel}
    assert len(zum_grad) == 6 == math.factorial(4) // (math.factorial(2) * math.factorial(2))
    h1 = adj_aus_kanten(H1_N, H1_KANTEN)
    assert automorphismen(h1) == 8
    gleiche_gestalt = 0
    for c in alle:
        adj = adj_aus_kanten(H1_N, pruefer_decode(c, H1_N))
        if ahu_paar(h1, adj)[0]:
            gleiche_gestalt += 1
    assert gleiche_gestalt == 90 == math.factorial(6) // 8


@pytest.mark.parametrize("n", [3, 4, 5, 6, 7])
def test_decoder_ist_umkehrbar_und_zaehlt_n_hoch_n_minus_2(n):
    codes = list(itertools.product(range(n), repeat=n - 2))
    gesehen = set()
    for c in codes:
        kanten = pruefer_decode(c, n)
        adj = adj_aus_kanten(n, kanten)
        assert ist_baum(adj) and len(kanten) == n - 1
        assert pruefer_encode(adj) == c
        gesehen.add(frozenset(kanten_menge(kanten)))
    assert len(gesehen) == n ** (n - 2)


def test_kleine_faelle_und_fehler():
    assert pruefer_decode((), 1) == [] and kanten_menge(pruefer_decode((), 2)) == {(0, 1)}
    assert {frozenset(kanten_menge(pruefer_decode((c,), 3))) for c in range(3)} == {frozenset({(0, 1), (1, 2)}), frozenset({(0, 1), (0, 2)}), frozenset({(0, 2), (1, 2)})}
    for code, n in (((0,), 4), ((4, 0), 4), ((-1, 0), 4), ((), 0), ((0,), 1)):
        with pytest.raises(ValueError):
            pruefer_decode(code, n)


def test_zufallsbaum_ist_gleichverteilt_beschriftet_n4():
    rng = SplitMix64(2026)
    zaehl = Counter(frozenset(kanten_menge(kanten_aus_adj(zufallsbaum(rng, 4)[1]))) for _ in range(16000))
    assert len(zaehl) == 16                                              # alle 4^2 = 16 Bäume kommen vor
    assert all(abs(v - 1000) < 5 * math.sqrt(1000) for v in zaehl.values())


def test_umbenennen_erhaelt_die_gestalt_und_aendert_die_namen():
    rng = SplitMix64(5)
    for n in (5, 12, 40):
        _, a = zufallsbaum(rng, n)
        b = umbenennen(a, rng)
        assert ist_baum(b) and gradfolge(a) == gradfolge(b) and ahu_paar(a, b)[0]
    p = pfad(5)
    assert umbenennen_mit(p, [4, 3, 2, 1, 0]) == [[1], [0, 2], [1, 3], [2, 4], [3]]


def test_pfad_stern_raupe_spinne_gestalten():
    assert gradfolge(pfad(5)) == [1, 1, 2, 2, 2] and gradfolge(stern(5)) == [1, 1, 1, 1, 4]
    r = raupe(3, [1, 0, 2])
    assert len(r) == 6 and ist_baum(r) and len(blaetter(r)) == 3 and sorted(len(a) for a in r) == [1, 1, 1, 2, 2, 3]
    s = spinne([1, 2, 3])
    assert len(s) == 7 and len(s[0]) == 3 and ist_baum(s)


@pytest.mark.parametrize("k", [2, 3, 4, 7])
def test_gabel_paar_n_9k_plus_1_gleiche_gradfolge_nicht_isomorph(k):
    a, b = gabel(k, 3, False), gabel(k, 3, True)
    assert len(a) == len(b) == 9 * k + 1 and ist_baum(a) and ist_baum(b)
    assert gradfolge(a) == gradfolge(b) and ahu_paar(a, b)[0] is False
    assert zentrum(a) == [0] and len(a[0]) == k


@pytest.mark.parametrize("k", [4, 5, 9])
def test_spinne_paar_gleiche_knotenzahl_gradfolge_zentrum_und_hoehe(k):
    a, b = spinne(spinne_beine_t1(k, 4)), spinne(spinne_beine_t2(k, 4))
    assert len(a) == len(b) and gradfolge(a) == gradfolge(b) and ahu_paar(a, b)[0] is False
    assert zentrum(a) == zentrum(b) == [0]
    hoehe = lambda adj: max(_abstaende(adj, 0).values())  # noqa: E731
    assert hoehe(a) == hoehe(b) == 5


def _abstaende(adj, quelle):
    d = {quelle: 0}
    q = deque([quelle])
    while q:
        u = q.popleft()
        for w in adj[u]:
            if w not in d:
                d[w] = d[u] + 1
                q.append(w)
    return d


def zentrum_durchmesser(adj):
    """Unabhängige Fassung: Mitte eines längsten Weges (zweimal Breitensuche)."""
    d0 = _abstaende(adj, 0)
    u = max(d0, key=lambda v: (d0[v], v))
    d1 = _abstaende(adj, u)
    v = max(d1, key=lambda x: (d1[x], x))
    eltern = {u: -1}
    q = deque([u])
    while q:
        x = q.popleft()
        for w in adj[x]:
            if w not in eltern:
                eltern[w] = x
                q.append(w)
    weg = [v]
    while weg[-1] != u:
        weg.append(eltern[weg[-1]])
    m = len(weg)
    return sorted([weg[m // 2]] if m % 2 == 1 else [weg[m // 2 - 1], weg[m // 2]])


def test_zentrum_stimmt_mit_der_durchmesser_methode_ueberein():
    rng = SplitMix64(99)
    for n in list(range(1, 30)) * 6:
        _, adj = zufallsbaum(rng, n)
        assert sorted(zentrum(adj)) == zentrum_durchmesser(adj), n
    for adj in (pfad(2), pfad(3), pfad(10), pfad(11), stern(6), spinne([2, 2, 3])):
        assert sorted(zentrum(adj)) == zentrum_durchmesser(adj)


def test_zentrum_zaehlt_die_kantenzugriffe_beim_schaelen():
    z = {"peel": 0}
    zentrum(pfad(5), z)
    assert z["peel"] == 4                                                # Handwert H8: P5 hat 4 Kantenzugriffe beim Schälen


def test_ist_baum_erkennt_nichtbaeume():
    assert not ist_baum([]) and not ist_baum([[1], [0], [3], [2]])         # zwei getrennte Kanten
    assert not ist_baum([[1, 2], [0, 2], [0, 1]])                          # Dreieck
    assert ist_baum([[]])
