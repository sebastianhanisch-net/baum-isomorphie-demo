"""Bäume zählen: Aufzählung aller freien Bäume (Gestalten) aus den Wurzelbäumen, Otter-Formel, asymmetrische Gestalten aus erzeugenden Funktionen und die Anteile
mit einer Symmetrie in beiden Zählweisen.

Drei voneinander unabhängige Wege zu t(n) (Zahl der Gestalten = freien Bäume): (1) Aufzählung aller Wurzelbäume und Zusammenfassen nach der Kanonform mit dem
Zentrum als Wurzel, (2) die Otter-Formel aus den Zahlen r(n) der Wurzelbäume (Euler-Transformation, nur ganze Zahlen), (3) die Literaturliste OEIS A000055
(Lesestufe K, nur Gegenprobe in tests/ und constants). Zu a(n) (asymmetrische Gestalten): Aufzählung (n <= 14) und erzeugende Funktionen mit ganzen Zahlen für
jedes n; die Literaturliste OEIS A000220 dient als Gegenprobe. Zählweisen: beschriftet gleichverteilt (jeder der n^(n-2) Bäume gleich wahrscheinlich) und
unbeschriftet gleichgewichtet (jede Gestalt gleich wichtig)."""

import math
from fractions import Fraction
from functools import lru_cache

from bim_algorithm import automorphismen, kanonform
from bim_trees import adj_aus_kanten


# ---------------------------------------------------------------------------------------------------------------------------------- Aufzählung
@lru_cache(maxsize=None)
def wurzelbaeume_bis(n_max):
    """Alle Wurzelbäume mit 1..n_max Knoten als verschachtelte Tupel (Kinder als nicht absteigende Folge in der Erzeugungsreihenfolge). Rückgabe: {Knotenzahl: Liste}."""
    alle = [(1, ())]
    je_groesse = {1: [()]}
    for m in range(2, n_max + 1):
        neu = []

        def rec(start, rest, gewaehlt):
            if rest == 0:
                neu.append(tuple(gewaehlt))
                return
            for idx in range(start, len(alle)):
                g, form = alle[idx]
                if g > rest:
                    break
                gewaehlt.append(form)
                rec(idx, rest - g, gewaehlt)
                gewaehlt.pop()

        rec(0, m - 1, [])
        je_groesse[m] = neu
        alle.extend((m, f) for f in neu)
    return je_groesse


def adj_aus_wurzelbaum(form):
    """Nachbarlisten eines verschachtelten Tupels; die Wurzel ist Knoten 0."""
    kanten = []
    zaehler = [1]

    def bau(f, v):
        for kind in f:
            w = zaehler[0]
            zaehler[0] += 1
            kanten.append((v, w))
            bau(kind, w)

    bau(form, 0)
    return adj_aus_kanten(zaehler[0], kanten)


@lru_cache(maxsize=None)
def gestalten_aufzaehlen(n):
    """Alle freien Bäume (Gestalten) mit n Knoten: {Kanonform: |Aut|}. Aus allen Wurzelbäumen mit n Knoten, zusammengefasst nach der Kanonform mit dem Zentrum als Wurzel."""
    gefunden = {}
    for form in wurzelbaeume_bis(n)[n]:
        adj = adj_aus_wurzelbaum(form)
        schluessel = kanonform(adj)
        if schluessel not in gefunden:
            gefunden[schluessel] = automorphismen(adj)
    return gefunden


# ---------------------------------------------------------------------------------------------------------------------------------------- Otter
def wurzelbaeume_zahlen(n_max):
    """r(1..n_max) nach der Euler-Transformation r(n+1) = (1/n) * sum_{k=1..n} (sum_{d | k} d r(d)) r(n-k+1); Index = n, r[0] = 0."""
    r = [0] * (n_max + 2)
    r[1] = 1
    for n in range(1, n_max):
        s = 0
        for k in range(1, n + 1):
            s += sum(d * r[d] for d in range(1, k + 1) if k % d == 0) * r[n - k + 1]
        if s % n:
            raise ArithmeticError("Euler-Transformation nicht ganzzahlig")
        r[n + 1] = s // n
    return r[: n_max + 1]


def freie_baeume_zahlen(n_max):
    """t(1..n_max) nach Otter: t(n) = r(n) - sum_{1 <= i < n/2} r(i) r(n-i) - [n gerade] r(n/2) (r(n/2) - 1) / 2; Index = n, t[0] = 0."""
    r = wurzelbaeume_zahlen(n_max)
    t = [0] * (n_max + 1)
    for n in range(1, n_max + 1):
        v = r[n] - sum(r[i] * r[n - i] for i in range(1, (n + 1) // 2))
        if n % 2 == 0:
            v -= r[n // 2] * (r[n // 2] - 1) // 2
        t[n] = v
    return t


# ------------------------------------------------------------------------------------------------------------------ asymmetrische Gestalten (erzeugende Funktionen)
def _mul(a, b, n_max):
    out = [0] * (n_max + 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                if i + j > n_max:
                    break
                if y:
                    out[i + j] += x * y
    return out


def _mengen_produkt(c, n_max):
    """Produkt über m von (1 + x^m)^c[m]: erzeugende Funktion der Mengen paarweise verschiedener Bäume, c[m] Bäume gibt es mit m Knoten."""
    p = [0] * (n_max + 1)
    p[0] = 1
    for m in range(1, n_max + 1):
        if c[m]:
            f = [0] * (n_max + 1)
            for j in range(n_max // m + 1):
                f[m * j] = math.comb(c[m], j)
            p = _mul(p, f, n_max)
    return p


@lru_cache(maxsize=None)
def _asym_wurzelbaeume_nach_hoehe(n_max):
    """Folge A_0, A_1, ...: A_h[m] = Zahl der asymmetrischen Wurzelbäume mit m Knoten und Höhe <= h. Asymmetrisch: die Kinder sind paarweise verschiedene
    asymmetrische Wurzelbäume (zwei gleiche Kinder gäben einen Tausch)."""
    a = [0] * (n_max + 1)
    a[1] = 1
    folge = [a]
    while True:
        p = _mengen_produkt(folge[-1], n_max)
        neu = [0] + p[:n_max]
        if neu == folge[-1]:
            return tuple(tuple(x) for x in folge)
        folge.append(neu)


@lru_cache(maxsize=None)
def asymmetrische_freie_zahlen(n_max):
    """a(1..n_max): Zahl der freien Bäume mit n Knoten ohne nichttriviale Automorphismen, nur aus erzeugenden Funktionen (ohne Aufzählung und ohne Literaturliste).
    Ein Zentrum: Wurzel im Zentrum mit Radius r >= 1 hat mindestens zwei Kinder der Höhe r-1 und alle Kinder höchstens dieser Höhe; zwei Zentren: zwei
    verschiedene asymmetrische Hälften gleicher Höhe, durch eine Kante verbunden. Index = n, a[0] = 0."""
    folge = _asym_wurzelbaeume_nach_hoehe(n_max)
    nullen = [0] * (n_max + 1)

    def hoechstens(h):
        if h < 0:
            return nullen
        return list(folge[min(h, len(folge) - 1)])

    def genau(h):
        if h == 0:
            return hoechstens(0)
        return [x - y for x, y in zip(hoechstens(h), hoechstens(h - 1))]

    gesamt = [0] * (n_max + 1)
    gesamt[1] += 1                                            # ein einzelner Knoten
    for r in range(1, n_max + 1):
        e = genau(r - 1)
        if not any(e):
            break
        pu = _mengen_produkt(hoechstens(r - 2), n_max)
        pe = _mengen_produkt(e, n_max)
        mehr = list(pe)
        mehr[0] -= 1                                          # keine Kinder der Höhe r-1 abziehen
        for m in range(1, n_max + 1):
            mehr[m] -= e[m]                                   # genau ein Kind der Höhe r-1 abziehen
        t = _mul(pu, mehr, n_max)
        for m in range(1, n_max + 1):
            gesamt[m] += t[m - 1]
    for r in range(0, n_max + 1):
        e = genau(r)
        if not any(e):
            break
        quadrat = _mul(e, e, n_max)
        for m in range(1, n_max + 1):
            doppelt = e[m // 2] if m % 2 == 0 else 0          # Paare gleicher Hälften: e(x^2)
            gesamt[m] += (quadrat[m] - doppelt) // 2
    return tuple(gesamt)


# -------------------------------------------------------------------------------------------------------------------------------- Anteile, Zahlen
def cayley(n):
    """Zahl der beschrifteten Bäume n^(n-2) (n = 1: ein Baum)."""
    return 1 if n <= 2 else n ** (n - 2)


def anteil_beschriftet_mit_symmetrie(n):
    """Exakter Anteil der beschrifteten Bäume (Zählweise: gleichverteilt) mit nichttrivialem Automorphismus: 1 - n! a(n) / n^(n-2). Gebrochen."""
    a = asymmetrische_freie_zahlen(max(n, 2))
    return 1 - Fraction(math.factorial(n) * a[n], cayley(n))


def anteil_unbeschriftet_mit_symmetrie(n):
    """Exakter Anteil der Gestalten (Zählweise: jede Gestalt gleich wichtig) mit nichttrivialem Automorphismus: 1 - a(n) / t(n). Gebrochen."""
    a = asymmetrische_freie_zahlen(max(n, 2))
    t = freie_baeume_zahlen(max(n, 2))
    return 1 - Fraction(a[n], t[n])


def beschriftete_je_gestalt(n, aut):
    """Zahl der beschrifteten Bäume einer Gestalt mit |Aut| = aut: n! / |Aut|."""
    return math.factorial(n) // aut
