"""Eingefrorene Messtabellen: lädt `bim_tables.json` (erzeugt von `tools/bim_make_tables.py`).

Die Datei enthält ganze Zahlen (Summen, Schritte, Zahlen der Bäume) und daraus abgeleitete Gleitkommazahlen; Quotienten und Anteile entstehen hier aus den ganzen Zahlen,
damit jede Zahl in README und App nachgerechnet werden kann (tests/test_claims.py)."""

import json
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

DATEI = Path(__file__).resolve().parent / "bim_tables.json"


@lru_cache(maxsize=1)
def lade():
    return json.loads(DATEI.read_text(encoding="utf-8"))


def kosten_zelle(reihe, familie, paartyp, n):
    """Die Zelle (Messreihe 1 oder 2, Familie, Paartyp, nominelles n) aus der Tabelle; KeyError, wenn es sie nicht gibt."""
    for z in lade()["kosten"]:
        if z["reihe"] == reihe and z["familie"] == familie and z["paartyp"] == paartyp and z["n"] == n:
            return z
    raise KeyError((reihe, familie, paartyp, n))


def hat_kosten_zelle(reihe, familie, paartyp, n):
    try:
        kosten_zelle(reihe, familie, paartyp, n)
        return True
    except KeyError:
        return False


def haerte_zeile(typ, k):
    for z in lade()["haerte"][typ]:
        if z["k"] == k:
            return z
    raise KeyError((typ, k))


def exakte_zahlen(n):
    """(a(n), t(n)) aus der Tabelle für n = 2..100: Zahl der asymmetrischen und aller freien Bäume (exakte ganze Zahlen)."""
    z = lade()["exakt"][str(n)]
    return z["a"], z["t"]


def anteile_aus_tabelle(n):
    """(Anteil beschriftet mit Symmetrie, Anteil unbeschriftet mit Symmetrie) als Fraction, aus a(n) und t(n) der Tabelle."""
    import math

    a, t = exakte_zahlen(n)
    cay = 1 if n <= 2 else n ** (n - 2)
    return 1 - Fraction(math.factorial(n) * a, cay), 1 - Fraction(a, t)
