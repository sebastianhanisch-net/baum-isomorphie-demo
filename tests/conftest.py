"""Gemeinsame Fixtures: die Mini-Instanzen, an denen jede Einheit von Hand geprüft wird (DEMO-PLAYBOOK §1b).

Handbeispiel H1 (Prüfer, von Hand gerechnet; Wert der Linie, hier als Handwert, nicht als Quelldatei einer anderen Demo): n = 6, Kanten 1-3, 2-3, 3-4, 4-5, 4-6 (1-basiert),
Code (3, 3, 4, 4), Grade 1, 1, 3, 3, 1, 1; |Aut| = 8, also 6!/8 = 90 Codes für diese Gestalt; 4!/(2!·2!) = 6 Bäume zu diesen Graden; 1296 Bäume mit 6 Knoten.
Hier 0-basiert: Code (2, 2, 3, 3), Kanten (0,2), (1,2), (2,3), (3,4), (3,5).

Handbeispiel H5: B7 mit den Knoten 0 = c (Zentrum), 1 = x (Blatt), 2 = y, 3 = y1, 4 = z, 5 = z1, 6 = z2; Kanonform ((()())(())()), |Aut| = 2 (die zwei Blätter an z), 7!/2 = 2520.
Pfad aus vier Knoten P4: zwei Zentren (1 und 2), Kanonform (())|(()), |Aut| = 2; P4 anders benannt: Kanten (1,0), (0,3), (3,2)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bim_trees import adj_aus_kanten  # noqa: E402

H1_N = 6
H1_CODE = (2, 2, 3, 3)
H1_KANTEN = [(0, 2), (1, 2), (2, 3), (3, 4), (3, 5)]
B7_KANTEN = [(0, 1), (0, 2), (2, 3), (0, 4), (4, 5), (4, 6)]
B7_FORM = "((()())(())())"
P4_KANTEN = [(0, 1), (1, 2), (2, 3)]
P4_ANDERS_KANTEN = [(1, 0), (0, 3), (3, 2)]


@pytest.fixture
def h1():
    return H1_N, H1_KANTEN, H1_CODE


@pytest.fixture
def b7():
    return adj_aus_kanten(7, B7_KANTEN)
