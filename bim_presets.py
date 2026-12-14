"""Permalink (Begrenzen), Presets und Zufalls-Seed-Button (Standardmuster aus dem Demo-Portfolio).

Jeder Regler der Seitenleiste steht in SETTING_SPECS (tests/test_layout.py prüft das): Zahlen mit Grenzen und Auswahl."""

import random
from dataclasses import dataclass

import streamlit as st

import bim_constants as C


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: type
    default: object
    lo: float | None = None
    hi: float | None = None
    options: tuple | None = None


SETTING_SPECS = {
    "beispiel_select": SettingSpec("bsp", str, C.DEFAULTS["beispiel"], options=C.BEISPIELE),
    "wurzel_select": SettingSpec("wz", str, C.DEFAULTS["wurzel"], options=C.WURZELN),
    "seed_input": SettingSpec("seed", int, C.DEFAULT_SEED, 0, C.SEED_MAX),
    "n_zaehl_slider": SettingSpec("nz", int, C.DEFAULT_N_ZAEHL, C.N_ZAEHL_MIN, C.N_ZAEHL_MAX),
    "n_symm_slider": SettingSpec("ns", int, C.DEFAULT_N_SYMM, C.N_SYMM_MIN, C.N_SYMM_MAX),
    "familie_select": SettingSpec("fam", str, C.DEFAULTS["familie"], options=C.FAMILIEN),
    "paartyp_select": SettingSpec("pt", str, C.DEFAULTS["paartyp"], options=C.PAARTYPEN),
    "n_kosten_select": SettingSpec("nk", int, C.DEFAULT_N_KOSTEN, options=C.N_KOSTEN_OPTIONEN),
    "typ_select": SettingSpec("typ", str, C.DEFAULTS["typ"], options=C.TYPEN_HAERTE),
    "k_slider": SettingSpec("k", int, C.DEFAULT_K, C.K_MIN, C.K_MAX),
}
PRESET_KEYS = {"beispiel": "beispiel_select", "wurzel": "wurzel_select", "seed": "seed_input", "n_zaehl": "n_zaehl_slider", "n_symm": "n_symm_slider",
               "familie": "familie_select", "paartyp": "paartyp_select", "n_kosten": "n_kosten_select", "typ": "typ_select", "k": "k_slider"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def bounds(state_key):
    spec = SETTING_SPECS[state_key]
    return spec.lo, spec.hi


def begrenzen(spec, value):
    """Wert auf die Grenzen bzw. Auswahl des Reglers bringen; None, wenn er nicht zu retten ist (dann gilt der Standard)."""
    if spec.options is not None:
        return value if value in spec.options else None
    if spec.lo is not None:
        value = max(spec.lo, value)
    if spec.hi is not None:
        value = min(spec.hi, value)
    return value


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen, auf die Reglergrenzen begrenzt."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                value = spec.caster(qp[spec.url_param])
            except (ValueError, TypeError):
                continue
            value = begrenzen(spec, value)
            if value is not None:
                st.session_state[state_key] = value
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def apply_preset(name):
    """Setzt jeden Regler, auch den, zu dem das Preset nichts sagt (Standardwert): die Hervorhebung muss zum angezeigten Fall passen."""
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = C.PRESETS[name].get(key, SETTING_SPECS[state_key].default)


def aktives_preset():
    """Name des Presets, dessen Werte GENAU den aktuellen Einstellungen entsprechen, sonst None.

    Zustandslos: verglichen wird jeder Regler aus SETTING_SPECS (ein Preset ohne Eintrag für einen Regler meint dessen Standardwert) mit dem Session State."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(
            st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
            for state_key, spec in SETTING_SPECS.items()
        ):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben (`type="primary"`)."""
    if not C.PRESETS:
        return
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielszenario laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )


def randomize_seed():
    st.session_state["seed_input"] = random.randint(0, C.SEED_MAX)
