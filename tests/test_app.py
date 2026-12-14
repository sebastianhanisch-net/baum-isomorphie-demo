"""End-to-end Smoke-Test via Streamlits offiziellem AppTest-Framework: laedt app.py mit den
Standardeinstellungen, klickt jeden Preset-Button und faehrt jeden Slider an seine Grenzen und prueft, dass
kein Python-Fehler auftritt - insbesondere `streamlit.errors.StreamlitDuplicateElementId` (mehrere
st.plotly_chart-Aufrufe ohne eindeutiges key= koennen zufaellig identischen Inhalt rendern und kollidieren)
und `StreamlitAPIException` bei Slidern mit berechneten Grenzen (min == max)."""

import os

from streamlit.testing.v1 import AppTest

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))  # unter Last (parallele Läufe) reichen 180 s nicht immer; Umgebungsvariable zum Anpassen
AUTOPLAY_MARKER = "\u25b6"  # Auto-Play-Buttons (Animation mit sleep) im Smoke-Test auslassen


def _fresh_app() -> AppTest:
    at = AppTest.from_file(APP_PATH)
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    return at


def test_app_loads_without_exception():
    _fresh_app()


def test_every_button_click_does_not_raise():
    labels = [b.label for b in _fresh_app().button]
    assert labels, "keine Buttons gefunden"
    for index, label in enumerate(labels):
        if AUTOPLAY_MARKER in label:
            continue
        at = _fresh_app()
        at.button[index].click().run(timeout=TIMEOUT)
        assert not at.exception, (label, [str(e) for e in at.exception])


def test_every_slider_at_its_min_and_max_does_not_raise():
    labels = [s.label for s in _fresh_app().slider]
    assert labels, "keine Slider gefunden"
    for index, label in enumerate(labels):
        for edge in ("min", "max"):
            at = _fresh_app()
            slider = at.slider[index]
            value = slider.min if edge == "min" else slider.max
            if isinstance(slider.value, int):
                value = int(value)
            slider.set_value(value).run(timeout=TIMEOUT)
            assert not at.exception, (label, edge, [str(e) for e in at.exception])


# ---------------------------------------------------------------------------------------------------------------------- zusätzliche Tests (unter der Vorlage)

import bim_constants as C  # noqa: E402

def _texte(at):
    return " ".join([m.value for m in at.markdown] + [s.value for s in at.subheader] + [s.value for s in at.success] + [i.value for i in at.info]
                    + [w.value for w in at.warning] + [e.value for e in at.error])


def test_standardansicht_zeigt_handbeispiel_und_alle_abschnitte():
    at = _fresh_app()
    text = _texte(at)
    assert any(m.label == "Dieselbe Gestalt? (AHU)" and m.value == "ja" for m in at.metric)
    assert any(m.label == "Symmetrien |Aut| (Baum 1)" and m.value == "2" for m in at.metric)
    for kopf in ("Kanonform-Werkstatt", "Kernfrage", "Experiment 2", "Experiment 3", "Experiment 4", "Experiment 5", "Wo die Annahmen enden"):
        assert kopf in text, kopf
    assert [e.label for e in at.expander][-1] == "📐 Mathematische Formulierung"
    assert any(e.label == "So funktioniert die Baum-Isomorphie" for e in at.expander)
    assert any("((()())(())())" in c.value for c in at.code)


def test_jede_auswahl_jedes_selectbox_und_select_slider_laeuft():
    at = _fresh_app()
    for key, optionen in (("beispiel_select", C.BEISPIELE), ("wurzel_select", C.WURZELN), ("familie_select", C.FAMILIEN), ("paartyp_select", C.PAARTYPEN), ("typ_select", C.TYPEN_HAERTE)):
        for v in optionen:
            at.sidebar.selectbox(key=key).set_value(v).run(timeout=TIMEOUT)
            assert not at.exception, (key, v, [str(e) for e in at.exception])
    for n in C.N_KOSTEN_OPTIONEN:
        at.sidebar.select_slider(key="n_kosten_select").set_value(n).run(timeout=TIMEOUT)
        assert not at.exception, (n, [str(e) for e in at.exception])


def test_familien_mal_paartyp_mal_n_an_den_raendern_ohne_ausnahme():
    at = _fresh_app()
    for familie in C.FAMILIEN:
        for paartyp in C.PAARTYPEN:
            for n in (C.N_KOSTEN_OPTIONEN[0], C.N_KOSTEN_OPTIONEN[-1]):
                at.sidebar.selectbox(key="familie_select").set_value(familie)
                at.sidebar.selectbox(key="paartyp_select").set_value(paartyp)
                at.sidebar.select_slider(key="n_kosten_select").set_value(n).run(timeout=TIMEOUT)
                assert not at.exception, (familie, paartyp, n, [str(e) for e in at.exception])


def test_wurzel_mal_beispiel_zusammen_und_seed_an_den_raendern():
    at = _fresh_app()
    for beispiel in C.BEISPIELE:
        for wurzel in C.WURZELN:
            at.sidebar.selectbox(key="beispiel_select").set_value(beispiel)
            at.sidebar.selectbox(key="wurzel_select").set_value(wurzel).run(timeout=TIMEOUT)
            assert not at.exception, (beispiel, wurzel, [str(e) for e in at.exception])
    for seed in (0, C.SEED_MAX):
        at.sidebar.number_input(key="seed_input").set_value(seed).run(timeout=TIMEOUT)
        assert not at.exception, (seed, [str(e) for e in at.exception])


def test_haerte_typ_mal_k_ueber_den_ganzen_bereich():
    at = _fresh_app()
    for typ in C.TYPEN_HAERTE:
        for k in range(C.K_MIN, C.K_MAX + 1):
            at.sidebar.selectbox(key="typ_select").set_value(typ)
            at.sidebar.slider(key="k_slider").set_value(k).run(timeout=TIMEOUT)
            assert not at.exception, (typ, k, [str(e) for e in at.exception])


def test_n_zaehl_und_n_symm_ueber_den_ganzen_bereich_in_schritten():
    at = _fresh_app()
    for n in list(range(C.N_ZAEHL_MIN, 17)) + [20, C.N_ZAEHL_MAX]:
        at.sidebar.slider(key="n_zaehl_slider").set_value(n).run(timeout=TIMEOUT)
        assert not at.exception, (n, [str(e) for e in at.exception])
    for n in list(range(C.N_SYMM_MIN, 14)) + [30, 31, 60, 99, C.N_SYMM_MAX]:
        at.sidebar.slider(key="n_symm_slider").set_value(n).run(timeout=TIMEOUT)
        assert not at.exception, (n, [str(e) for e in at.exception])


def test_permalink_uebernimmt_werte_und_begrenzt_sie():
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    at.query_params["k"] = "99"
    at.query_params["nk"] = "100"
    at.query_params["fam"] = "Unsinn"
    at.query_params["typ"] = "Spinne"
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    assert at.sidebar.slider(key="k_slider").value == C.K_MAX
    assert at.sidebar.select_slider(key="n_kosten_select").value == C.DEFAULT_N_KOSTEN
    assert at.sidebar.selectbox(key="familie_select").value == "Zufall" and at.sidebar.selectbox(key="typ_select").value == "Spinne"
