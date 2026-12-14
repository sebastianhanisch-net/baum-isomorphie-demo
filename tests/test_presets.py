"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen, jedes Preset zeigt, was sein Name sagt (mindestens eines ohne Effekt)."""

import bim_constants as C
import bim_evaluation as EV
import bim_presets as P


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_inside_the_regler_grenzen():
    for name, preset in C.PRESETS.items():
        for key, state_key in P.PRESET_KEYS.items():
            spec = P.SETTING_SPECS[state_key]
            wert = preset[key]
            if spec.options is not None:
                assert wert in spec.options, (name, key)
            else:
                assert spec.lo <= wert <= spec.hi, (name, key)


def test_default_preset_equals_the_default_settings():
    assert EV.Settings(**C.PRESETS["Standardfall: B7 und die umbenannte Kopie"]) == EV.Settings()
    assert next(iter(C.PRESETS)) == "Standardfall: B7 und die umbenannte Kopie"


def test_kein_preset_gleicht_einem_anderen():
    werte = [tuple(sorted(p.items())) for p in C.PRESETS.values()]
    assert len(set(werte)) == len(werte)


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_begrenzen_zieht_werte_auf_die_grenzen_und_verwirft_unbekannte_auswahl():
    assert P.begrenzen(P.SETTING_SPECS["n_symm_slider"], 999) == C.N_SYMM_MAX and P.begrenzen(P.SETTING_SPECS["n_symm_slider"], -5) == C.N_SYMM_MIN
    assert P.begrenzen(P.SETTING_SPECS["seed_input"], 10**12) == C.SEED_MAX
    assert P.begrenzen(P.SETTING_SPECS["familie_select"], "Unsinn") is None and P.begrenzen(P.SETTING_SPECS["familie_select"], "Spinne") == "Spinne"
    assert P.begrenzen(P.SETTING_SPECS["n_kosten_select"], 100) is None and P.begrenzen(P.SETTING_SPECS["n_kosten_select"], 128) == 128


# ---------------------------------------------------------------------------------------------------------------------- jedes Preset zeigt, was sein Name sagt

def _s(name):
    return EV.Settings(**C.PRESETS[name])


def test_preset_standardfall_gleiche_gestalt_aut_2():
    s = _s("Standardfall: B7 und die umbenannte Kopie")
    w = EV.analyse_werkstatt(s.beispiel, s.wurzel, s.seed)
    assert w.iso and w.form_gleich and w.aut1 == 2 and EV.verdict_werkstatt(w)[0] == "success"


def test_preset_falle_wurzel_knoten_0_zeigt_verschiedene_formen_bei_isomorphen_baeumen():
    s = _s("Falle: Wurzel Knoten 0")
    w = EV.analyse_werkstatt(s.beispiel, s.wurzel, s.seed)
    assert w.iso and not w.form_gleich and w.kanon1 == w.kanon2 and EV.verdict_werkstatt(w)[0] == "warning"


def test_preset_gleiche_gradfolge_nicht_isomorph():
    s = _s("Gleiche Gradfolge, nicht isomorph")
    w = EV.analyse_werkstatt(s.beispiel, s.wurzel, s.seed)
    assert w.gradfolge_gleich and not w.iso and w.kanon1 != w.kanon2


def test_preset_zwei_zentren_mit_wurzel_knoten_0_verschiedene_formen():
    s = _s("Zwei Zentren (Pfad aus vier Knoten)")
    w = EV.analyse_werkstatt(s.beispiel, s.wurzel, s.seed)
    assert len(w.zentren1) == 2 and w.iso and (w.form1, w.form2) == ("(((())))", "((())())") and w.kanon1 == w.kanon2


def test_preset_gestalten_zaehlen_n_12_gibt_551():
    s = _s("Gestalten zählen: n = 12")
    z = EV.analyse_zaehlen(s.n_zaehl)["zeilen"][-1]
    assert z["gestalten"] == z["aufgezaehlt"] == 551 and z["aufzaehlung_quelle"] == "live" and z["beschriftet"] == 12 ** 10


def test_preset_symmetrie_n_9_sinkt_gegenueber_n_8_in_beiden_zaehlweisen():
    s = _s("Symmetrie: n = 9 gegen n = 8")
    a = EV.analyse_symmetrie(s.n_symm, s.seed)
    assert a["n"] == 9 and a["besch"] < a["vor"]["besch"] and a["unbesch"] < a["vor"]["unbesch"]


def test_preset_ohne_effekt_n_6_jeder_baum_symmetrisch_und_sechs_gestalten():
    s = _s("Ohne Effekt: n = 6, jeder Baum symmetrisch")
    a = EV.analyse_symmetrie(s.n_symm, s.seed)
    assert a["besch"] == 1 and a["unbesch"] == 1 and a["stichprobe"] == 1.0 and EV.verdict_symmetrie(a)[0] == "info"
    z = EV.analyse_zaehlen(s.n_zaehl)["zeilen"][-1]
    assert z["gestalten"] == 6 and z["asymmetrisch"] == 0


def test_preset_zufallsbaeume_n_256_isomorph_backtracking_in_derselben_groessenordnung_wie_ahu():
    s = _s("Zufallsbäume n = 256, isomorph")
    a = EV.analyse_kosten(s.familie, s.paartyp, s.n_kosten, s.seed)
    z = a["zelle"]
    assert a["art"] == "live" and z["n_ist"] == 256 and all(z[x]["grenze"] == 0 for x in ("B1", "B2", "B3"))
    assert 0.5 <= z["B3"]["median"] / z["ahu"]["median"] <= 2 and z["B1"]["median"] <= 2 * z["ahu"]["median"]


def test_preset_gabel_k_10_backtracking_erreicht_die_grenze_ahu_nicht():
    s = _s("Härtefall Gabel k = 10")
    h = EV.analyse_haerte(s.typ, s.k)["live"]
    assert (s.typ, s.k) == ("Gabel", 10) and h["n"] == 91 and h["ahu"] < 1000
    assert all(h["stufen"][x]["ergebnis"] is None for x in ("B1", "B2", "B3"))


def test_preset_spinne_k_9_b3_waechst_stark_ahu_bleibt_klein():
    s = _s("Härtefall Spinne k = 9")
    h = EV.analyse_haerte(s.typ, s.k)["live"]
    assert (s.typ, s.k) == ("Spinne", 9) and h["stufen"]["B3"]["schritte"] > 15 * EV.analyse_haerte("Spinne", 6)["live"]["stufen"]["B3"]["schritte"] and h["ahu"] < 400
