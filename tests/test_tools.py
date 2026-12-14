"""Die Werkzeuge im Repo: `tools/bim_make_tables.py --check` rechnet die kleinen Zellen der eingefrorenen Datei neu und findet keine Abweichung; Aufbau der Datei."""

import json
import os
import subprocess
import sys
from pathlib import Path

import bim_constants as C

ROOT = Path(__file__).resolve().parent.parent


def test_check_rechnet_die_kleinen_zellen_neu_und_findet_nichts():
    env = {**os.environ, "OMP_NUM_THREADS": "1", "PYTHONUTF8": "1"}
    res = subprocess.run([sys.executable, "-B", str(ROOT / "tools" / "bim_make_tables.py"), "--check"], capture_output=True, text=True, encoding="utf-8", env=env,
                         cwd=ROOT, timeout=170, stdin=subprocess.DEVNULL)
    assert res.returncode == 0, res.stdout + res.stderr
    assert " 0 Fehler" in res.stdout, res.stdout


def test_eingefrorene_datei_hat_die_erwarteten_tabellen_und_raster():
    tab = json.loads((ROOT / "bim_tables.json").read_text(encoding="utf-8"))
    assert set(tab) >= {"meta", "enum", "exakt", "stichprobe", "falle", "kosten", "haerte"}
    assert [r["n"] for r in tab["enum"]] == list(range(1, C.N_ENUM_FROZEN + 1))
    assert sorted(int(k) for k in tab["exakt"]) == list(range(2, C.N_SYMM_MAX + 1))
    assert [r["n"] for r in tab["stichprobe"]] == list(C.STICHPROBE_TABELLE) and [r["n"] for r in tab["falle"]] == list(C.FALLE_N)
    assert tab["meta"]["fehler"] == 0 and tab["meta"]["grenze_frei"] == C.GRENZE_FREI and tab["meta"]["grenze_haerte"] == C.GRENZE_HAERTE_TABELLE
    assert {r["reihe"] for r in tab["kosten"]} == {1, 2}
    zellen = {r["reihe"]: {(x["familie"], x["paartyp"], x["n"]) for x in tab["kosten"] if x["reihe"] == r["reihe"]} for r in tab["kosten"]}
    assert zellen[1] == zellen[2]                                                  # gleiche Zellen in beiden Messreihen
    assert len(zellen[1]) == 14 + 7 + 7 + 14 + 12                                  # Zufall, Pfad, Stern, Raupe, Spinne (n ab 16)
    for typ in C.TYPEN_HAERTE:
        assert [r["k"] for r in tab["haerte"][typ]] == list(range(C.K_MIN, C.K_MAX + 1))
    assert tab["falle"][0]["falsch_zentrum"] == tab["falle"][1]["falsch_zentrum"] == tab["falle"][2]["falsch_zentrum"] == 0
