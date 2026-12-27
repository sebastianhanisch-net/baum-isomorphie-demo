"""Baum-Isomorphie: Kanonform, Symmetrie und die Kosten der Prüfung - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Wann sind zwei Bäume dieselbe Gestalt (isomorph)? Die Demo zeigt die Kanonform mit dem Zentrum als Wurzel, zählt die Gestalten (Otter-Formel gegen Aufzählung), misst den Anteil
der Bäume mit einer Symmetrie in zwei Zählweisen und vergleicht die Schritte von AHU und Rückverfolgung (Backtracking) nach Familie, bis zu gebauten Härtefällen.

Lauffähig mit: streamlit run app.py
"""

import math

import streamlit as st

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)  # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import bim_constants as C
import bim_evaluation as EV
import bim_tabellen as T
import bim_visualization as V
import bim_zaehlen as Z
from bim_layout import dunkles_design, kopf_css
from bim_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)

modul_frisch.aktualisieren(__file__)  # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Baum-Isomorphie – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _werkstatt(beispiel, wurzel, seed):
    return EV.analyse_werkstatt(beispiel, wurzel, seed)


@st.cache_data(show_spinner=False)
def _falle(seed):
    return [EV.wurzel_falle(n, seed) for n in C.FALLE_N]


@st.cache_data(show_spinner=False)
def _zaehlen(n):
    return EV.analyse_zaehlen(n)


@st.cache_data(show_spinner=False)
def _symmetrie(n, seed):
    return EV.analyse_symmetrie(n, seed)


@st.cache_data(show_spinner=False)
def _kosten(familie, paartyp, n, seed):
    return EV.analyse_kosten(familie, paartyp, n, seed)


@st.cache_data(show_spinner=False)
def _haerte(typ, k):
    return EV.analyse_haerte(typ, k)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in bim_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🌳 Wann sind zwei Bäume dieselbe Gestalt? Kanonform, Symmetrie und die Kosten der Prüfung")
st.markdown(
    """
Zwei Bäume sind **dieselbe Gestalt** (isomorph), wenn sich die Knoten so umbenennen lassen, dass die Kanten übereinstimmen. Hängt man jeden Baum an sein **Zentrum** und schreibt
die Teilbäume sortiert als Klammerfolge auf, entsteht die **Kanonform** (englisch canonical form): gleiche Form heißt gleiche Gestalt. Wie viel Arbeit die Prüfung kostet, hängt
von der Familie der Bäume ab und von der Zählregel für „Schritt“.

Anwendungsbeispiel: Zwei Leitungsnetze ohne Ring (erfundene Daten) sollen als „gleich gebaut“ erkannt werden, auch wenn die Standorte anders benannt sind. Alle Daten sind erfunden,
die Demo gibt keine Beratung. Gezählt wird in zwei Zählweisen, die nie vermischt werden: **beschriftet** (jeder Baum mit benannten Knoten einzeln, gleichverteilt) und **unbeschriftet**
(jede Gestalt einmal, gleichgewichtet).

Weiter unten: vier Abschnitte mit Rechnungen und Messungen (**🔬 Experiment 2 bis 5**), **🚧 Wo die Annahmen enden** und der Expander **📐 Mathematische Formulierung**.
"""
)

with st.expander("So funktioniert die Baum-Isomorphie", expanded=True):
    st.markdown(
        """
1. **Zentrum:** Blätter schichtweise abschälen, bis ein Knoten oder zwei benachbarte übrig sind. Das Zentrum ändert sich nicht, wenn man die Knoten umbenennt.
2. **Kanonform:** Mit dem Zentrum als Wurzel gilt für jeden Knoten: seine Form ist „(“, dann die Formen seiner Kinder in sortierter Reihenfolge, dann „)“. Ein Blatt ist „()“.
   Bei zwei Zentren werden beide Hälften sortiert aneinandergehängt.
3. **AHU** (Aho, Hopcroft, Ullman) vergibt statt der langen Zeichenfolge je Teilbaum eine Nummer (Etikett): gleiche sortierte Kind-Etiketten bekommen dieselbe Nummer. Die Etiketten der
   Wurzeln entscheiden. **Backtracking** (Rückverfolgung) probiert dagegen Knoten für Knoten eine Zuordnung und nimmt sie bei einem Widerspruch zurück; es hat drei Ausbaustufen (B1 bis B3).
4. **Die Falle:** Die Wurzel am Knoten mit der Nummer 0 aufzuhängen, gibt für dieselbe Gestalt verschiedene Formen, weil Knoten 0 in den zwei Bäumen nicht derselbe Platz ist.
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**1 · Zwei Bäume (Kanonform-Werkstatt)**")
    beispiel = st.selectbox("Beispiel", C.BEISPIELE, key="beispiel_select", help="Welche zwei Bäume verglichen werden. Die ersten drei sind fest und von Hand gerechnet, die zwei Zufallsbäume hängen vom Zufalls-Seed ab.")
    wurzel = st.selectbox("Wurzel für die Form", C.WURZELN, key="wurzel_select", help="Woran jeder Baum für die Klammerfolge aufgehängt wird. „Zentrum“ ist die Kanonform; die anderen Wahlen zeigen die Falle.")
    seed = st.number_input("Zufalls-Seed", *bounds("seed_input"), key="seed_input", step=1, help="Bestimmt die Zufallsbäume des Beispiels, die Stichprobe der Symmetrie und die Paare der Kosten-Messung (live).")
    st.button("🎲 Neuen Zufalls-Seed", width="stretch", on_click=randomize_seed)
    st.markdown("**2 · Gestalten zählen**")
    n_zaehl = st.slider("Knoten n", *bounds("n_zaehl_slider"), key="n_zaehl_slider", help=f"Otter-Formel bis n = {C.N_ZAEHL_MAX}; Aufzählung aller Wurzelbäume live bis n = {C.N_ENUM_LIVE}, eingefroren bis n = {C.N_ENUM_FROZEN}.")
    st.markdown("**3 · Symmetrie**")
    n_symm = st.slider("Knoten n", *bounds("n_symm_slider"), key="n_symm_slider", help=f"Exakter Anteil mit Symmetrie (live bis n = {C.N_EXAKT_LIVE}, darüber eingefroren) und eine Stichprobe von {C.STICHPROBE_BAEUME} gleichverteilten Zufallsbäumen.")
    st.markdown("**4 · Kosten nach Familie**")
    familie = st.selectbox("Familie", C.FAMILIEN, key="familie_select", help="Zufall = gleichverteilt beschriftet (Prüfer-Code); Pfad, Stern, Raupe und Spinne sind gebaute Familien.")
    paartyp = st.selectbox("Paartyp", C.PAARTYPEN, key="paartyp_select", help="Isomorph: zwei Umbenennungen derselben Gestalt. Gleiche Gradfolge, nicht isomorph: zwei verschiedene Gestalten (nicht für Pfad und Stern).")
    n_kosten = st.select_slider("Knoten n", options=C.N_KOSTEN_OPTIONEN, key="n_kosten_select", help=f"Bis n = {C.N_KOSTEN_LIVE_MAX} live gemessen, n = 1024 nur aus der eingefrorenen Tabelle. Spinne braucht n ≥ 16.")
    st.markdown("**5 · Härtefall**")
    typ = st.selectbox("Typ", C.TYPEN_HAERTE, key="typ_select", help="Gabel: k vertauschbare Äste, die sich tief unterscheiden. Spinne: k Beine, bei denen Grad, Zentrum und Höhe gleich sind.")
    k = st.slider("k", *bounds("k_slider"), key="k_slider", help="Zahl der Äste bzw. Beine.")

sync_query_params({"beispiel_select": beispiel, "wurzel_select": wurzel, "seed_input": int(seed), "n_zaehl_slider": int(n_zaehl), "n_symm_slider": int(n_symm),
                   "familie_select": familie, "paartyp_select": paartyp, "n_kosten_select": int(n_kosten), "typ_select": typ, "k_slider": int(k)})

settings = EV.Settings(beispiel, wurzel, int(seed), int(n_zaehl), int(n_symm), familie, paartyp, int(n_kosten), typ, int(k))

# ====================================================================================================================== 1 Kanonform-Werkstatt

st.markdown("## 🎯 Ergebnis: Kanonform-Werkstatt")
w = _werkstatt(settings.beispiel, settings.wurzel, settings.seed)
st.plotly_chart(V.build_baumpaar(w), width="stretch", key="baumpaar")
st.caption("Jeder Knoten zeigt seine Nummer (nur Namen; die Gestalt ändert sich beim Umbenennen nicht). Grün: Zentrum, orange: die gewählte Wurzel, falls sie nicht das Zentrum ist. Gezeichnet ist am Aufhängeknoten, "
           "Tiefe nach unten. Beim ersten Beispiel ist der zweite Baum der erste mit festen, anderen Nummern; die Zufallsbäume haben je zwölf Knoten (gleichverteilt beschriftet aus dem Prüfer-Code).")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Dieselbe Gestalt? (AHU)", "ja" if w.iso else "nein", delta="Zentrum als Wurzel", delta_color="off")
m2.metric("Zentren (Baum 1 | Baum 2)", f"{len(w.zentren1)} | {len(w.zentren2)}", delta="ein Knoten oder zwei Nachbarn", delta_color="off")
m3.metric("Symmetrien |Aut| (Baum 1)", EV.ganz(w.aut1), delta=f"{EV.ganz(math.factorial(w.n1) // w.aut1)} beschriftete Bäume dieser Gestalt", delta_color="off")
m4.metric("AHU-Schritte (beide Bäume)", EV.ganz(w.ahu_schritte), delta="Zählregel siehe unten", delta_color="off")
f1, f2 = st.columns(2)
f1.markdown(f"**Form Baum 1** (Wurzel: {w.wurzel.lower() if w.wurzel == C.WURZELN[0] else w.wurzel})")
f1.code(w.form1, language=None)
f2.markdown("**Form Baum 2**")
f2.code(w.form2, language=None)
st.caption("Jedes „(“ öffnet einen Knoten, „)“ schließt ihn; die Kinder stehen sortiert. Bei zwei Zentren stehen beide Hälften, getrennt durch „|“.")
st.caption(EV.verdict_automorphismen(w))
with st.expander("Schritt-Tabelle des AHU (beide Bäume, gemeinsame Etiketten)"):
    st.caption("Von den Blättern zur Wurzel: Knoten, die sortierten Etiketten seiner Kinder, sein Etikett. Gleiche Etiketten in beiden Bäumen sind gleiche Teilbäume.")
    t1, t2 = st.columns(2)
    t1.markdown("**Baum 1**")
    t1.dataframe([dict(z) for z in w.ahu1], hide_index=True, width="stretch")
    t2.markdown("**Baum 2**")
    t2.dataframe([dict(z) for z in w.ahu2], hide_index=True, width="stretch")
    zz = dict(w.ahu_zaehler)
    st.caption(f"AHU-Schritte = Kantenzugriffe beim Schälen ({zz['peel']}) + gelesene Kind-Etiketten ({zz['read']}) + Vergleiche beim Sortieren der Kind-Etiketten ({zz['cmp']}; eigene Einfügesortierung, "
               f"nicht die von CPython) + Wörterbuchzugriffe ({zz['dict']}) = {w.ahu_schritte}.")
bt_text = "; ".join(f"{s}: {'isomorph' if r is True else 'nicht isomorph' if r is False else 'Grenze'} nach {EV.ganz(st_)} Schritten" for s, r, st_ in w.bt)
perm_text = "" if w.permutation is None else (f" Naives Probieren aller Umbenennungen ({EV.ganz(math.factorial(w.n1))} Möglichkeiten): "
                                              f"{'isomorph' if w.permutation[0] else 'nicht isomorph'} nach {EV.ganz(w.permutation[1])} geprüften Permutationen (eigene Einheit).")
st.caption(f"Zum Vergleich, Backtracking (Breitensuche; Einheit: geprüfte freie Kandidaten + Vorprüfungen): {bt_text}.{perm_text}")

st.markdown("## ❓ Kernfrage: Wann ist es dieselbe Gestalt?")
st.markdown("Zwei Bäume sind dieselbe Gestalt, genau wenn ihre Kanonformen mit dem Zentrum als Wurzel gleich sind. Die Wurzel am Zentrum festzumachen ist wesentlich: Sie ist in beiden Bäumen derselbe Platz.")
kind, text = EV.verdict_werkstatt(w)
getattr(st, kind)(text)

st.markdown("**Falle: Wurzel am Knoten 0.** Isomorphe Zufallsbäume (T2 umbenannt), live gerechnet:")
fl = _falle(settings.seed)
st.plotly_chart(V.build_falle(fl), width="stretch", key="falle")
kind, text = EV.verdict_falle(fl)
getattr(st, kind)(text)
frozen_falle = {z["n"]: z for z in T.lade()["falle"]}
st.caption("Eingefroren (`tools/bim_make_tables.py`, feste Zufalls-Seeds): " + "; ".join(f"n = {n}: {frozen_falle[n]['falsch_knoten0']} von {frozen_falle[n]['paare']}" for n in C.FALLE_N) + ".")

st.markdown("---")

# ====================================================================================================================== 2 Gestalten zählen

st.subheader("🔬 Experiment 2: Wie viele verschiedene Gestalten gibt es?")
st.caption("Zwei Zählweisen nebeneinander: **beschriftet** (n^(n−2) Bäume mit benannten Knoten, Cayley) und **unbeschriftet** (jede Gestalt einmal, freie Bäume t(n)). Die Otter-Formel rechnet t(n) aus den Zahlen der Wurzelbäume; "
           "die Aufzählung bildet alle Wurzelbäume, hängt sie am Zentrum auf und fasst gleiche Kanonformen zusammen. Beide Wege sind unabhängig.")
zk = _zaehlen(settings.n_zaehl)
last = zk["zeilen"][-1]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Gestalten t(n) (freie Bäume)", EV.ganz(last["gestalten"]), delta="Otter-Formel", delta_color="off")
c2.metric("Wurzelbäume r(n)", EV.ganz(last["wurzelbaeume"]), delta="Euler-Transformation", delta_color="off")
c3.metric("Beschriftete Bäume n^(n−2)", EV.ganz(last["beschriftet"]), delta="Cayley", delta_color="off")
c4.metric("davon asymmetrische Gestalten a(n)", EV.ganz(last["asymmetrisch"]), delta="aus erzeugenden Funktionen", delta_color="off")
st.plotly_chart(V.build_zaehlen(zk["zeilen"]), width="stretch", key="zaehlen")
st.caption("Balken: Zahl der Gestalten t(n). Linie: n^(n−2)/n!, so viele Gestalten gäbe es, wenn jede Gestalt alle n! Beschriftungen hätte. Die Balken liegen darüber, weil symmetrische Gestalten weniger Beschriftungen haben.")
kind, text = EV.verdict_zaehlen(zk)
getattr(st, kind)(text)
st.dataframe(
    [{"n": r["n"], "Gestalten t(n)": EV.ganz(r["gestalten"]), "Aufgezählt": "–" if r["aufgezaehlt"] is None else f"{EV.ganz(r['aufgezaehlt'])} ({r['aufzaehlung_quelle']})",
      "Wurzelbäume r(n)": EV.ganz(r["wurzelbaeume"]), "Beschriftete Bäume": EV.ganz(r["beschriftet"]), "Asymmetrische a(n)": EV.ganz(r["asymmetrisch"]),
      "Beschriftungen je Gestalt (Mittel)": EV.dz(float(r["mittlere_beschriftungen"]), 1)} for r in zk["zeilen"]],
    hide_index=True, width="stretch",
)
if settings.n_zaehl <= 8:
    st.markdown(f"**Die {EV.ganz(last['gestalten'])} Gestalten mit n = {settings.n_zaehl} Knoten** (Kanonform, Symmetrien, beschriftete Bäume dieser Gestalt = n!/|Aut|):")
    gest = Z.gestalten_aufzaehlen(settings.n_zaehl)
    st.dataframe([{"Kanonform": f, "|Aut|": EV.ganz(a), "Beschriftete Bäume": EV.ganz(math.factorial(settings.n_zaehl) // a)} for f, a in sorted(gest.items(), key=lambda kv: (kv[1], kv[0]))],
                 hide_index=True, width="stretch")
st.caption("Literatur (nur Zusammenfassungen gelesen, Lesestufe K): Die Zahlen t(n) für n ≤ 20 stehen in der Folge A000055 der Online Encyclopedia of Integer Sequences, die der asymmetrischen Bäume in A000220, "
           "die der Wurzelbäume in A000081; die Tests vergleichen sie mit der eigenen Rechnung (kein eigener Beitrag, nur Gegenprobe).")

st.markdown("---")

# ====================================================================================================================== 3 Symmetrie

st.subheader("🔬 Experiment 3: Wie viele Bäume haben eine Symmetrie?")
st.caption("Ein Baum hat eine Symmetrie, wenn eine nichttriviale Umbenennung ihn nicht ändert (|Aut| > 1), sonst ist er asymmetrisch. Beschriftet: Anteil unter allen n^(n−2) Bäumen, 1 − n!·a(n)/n^(n−2). "
           "Unbeschriftet: Anteil unter den Gestalten, 1 − a(n)/t(n). Die Stichprobe zieht gleichverteilt beschriftete Bäume (Prüfer-Code), sie sagt nichts über die unbeschriftete Zählweise.")
with st.spinner(f"Ziehe {C.STICHPROBE_BAEUME} Zufallsbäume mit n = {settings.n_symm} …"):
    sy = _symmetrie(settings.n_symm, settings.seed)
s1, s2, s3 = st.columns(3)
s1.metric("Anteil mit Symmetrie, beschriftet", EV.dz(float(sy["besch"]), 4), delta="exakt", delta_color="off")
s2.metric("Anteil mit Symmetrie, unbeschriftet", EV.dz(float(sy["unbesch"]), 4), delta="exakt", delta_color="off")
s3.metric("Stichprobe (beschriftet)", EV.dz(sy["stichprobe"], 3), delta=f"{sy['mit']} von {EV.ganz(sy['baeume'])}", delta_color="off")
st.plotly_chart(V.build_symmetrie(EV.kurve_symmetrie(), sy), width="stretch", key="symmetrie")
kind, text = EV.verdict_symmetrie(sy)
getattr(st, kind)(text)
fz = T.lade()["stichprobe"]
st.caption("Eingefroren, größere n (gleichverteilt beschriftet): " + "; ".join(f"n = {r['n']}: {EV.dz(r['mit_symmetrie'] / r['baeume'], 4)} ({EV.ganz(r['baeume'])} Bäume)" for r in fz) + ".")

st.markdown("---")

# ====================================================================================================================== 4 Kosten nach Familie

st.subheader("🔬 Experiment 4: Was kostet die Prüfung nach Familie?")
st.caption("Schritte je Paar: AHU (Wörterbuch-Fassung) gegen Backtracking in drei Stufen (Breitensuche, Grenze 200.000 geprüfte freie Kandidaten): B1 Grad und Eltern, B2 mit Wurzeln im Zentrum, B3 mit Filter auf Teilbaumgröße und -höhe. "
           "Die Einheit ist je Verfahren eine andere (AHU: Kantenzugriffe, gelesene Etiketten, Vergleiche, Wörterbuchzugriffe; Backtracking: geprüfte freie Kandidaten plus Vorprüfungen); "
           "verglichen wird nur die Größenordnung. Zufall = gleichverteilt beschriftet (Prüfer-Code); unbeschriftet gleichgewichtete Bäume sind hier nicht gemessen.")
with st.spinner("Messe die Paare dieser Zelle (dauert bei großem n einige Sekunden) …"):
    ko = _kosten(settings.familie, settings.paartyp, settings.n_kosten, settings.seed)
kind, text = EV.verdict_kosten(ko)
getattr(st, kind)(text)
if ko["art"] in ("live", "eingefroren") and ko["zelle"] and ko["zelle"].get("paare"):
    st.dataframe(EV.kosten_tabelle(ko["zelle"]), hide_index=True, width="stretch")
    if ko["zelle"].get("verworfen"):
        st.caption(f"{ko['zelle']['verworfen']} gezogene Paare waren zufällig doch isomorph und zählen nicht (AHU entscheidet).")
    if ko["zelle"].get("perm"):
        st.caption(f"Naives Probieren aller Umbenennungen (n = 8, {ko['zelle']['perm']['paare']} Paare): im Mittel {EV.ganz(round(ko['zelle']['perm']['mittel']))} geprüfte Permutationen (eigene Einheit; 8! = {EV.ganz(math.factorial(8))}).")
    with st.expander("Gegenprobe: dieselbe Zelle in den zwei eingefrorenen Messreihen"):
        st.dataframe(EV.reihen_vergleich(ko), hide_index=True, width="stretch")
        st.caption("Mittel der Schritte je Paar; „≥“: mindestens ein Paar erreichte die Grenze, das Mittel ist dann eine Untergrenze. Die Messreihen haben verschiedene Zufalls-Seeds und gleiche Zellen.")
    reihen = EV.kosten_reihen(settings.familie, settings.paartyp)
    if reihen[1]["AHU"]:
        st.plotly_chart(V.build_kosten_reihe(reihen, settings.familie, settings.paartyp, settings.n_kosten), width="stretch", key="kosten_reihe")
        st.caption("Mittel der Schritte über n (eingefroren, Messreihe 1 als Linie, Messreihe 2 als Kreuze), logarithmische Achsen. Die Einheiten der vier Linien sind verschieden; ihre Abstände sind Größenordnungen, keine Zeit.")

st.markdown("---")

# ====================================================================================================================== 5 Härtefall

st.subheader("🔬 Experiment 5: Wenn Backtracking scheitert – Gabel und Spinne")
st.caption("Je Typ ein gebautes Paar mit gleicher Knotenzahl und Gradfolge, aber verschiedener Gestalt (Breitensuche, Stufen B1 bis B3). Gabel: der Unterschied liegt tief in einem von k Ästen; "
           "Spinne: Zentrum und Höhe sind gleich, nur die Beinlängen unterscheiden sich. Live mit Grenze 200.000, die Tabelle mit Grenze 3.000.000.")
with st.spinner("Rechne das Härtefall-Paar (bis zu einigen Sekunden) …"):
    ha = _haerte(settings.typ, settings.k)
kind, text = EV.verdict_haerte(ha)
getattr(st, kind)(text)
tab_h = EV.haerte_tabelle(settings.typ)
st.plotly_chart(V.build_haerte(tab_h, settings.typ, settings.k), width="stretch", key="haerte")
st.markdown("**Eingefrorene Tabelle** (Grenze 3.000.000 geprüfte freie Kandidaten; „≥“ = Grenze erreicht; Spalte „B3 Kopie“: B3 auf einer umbenannten Kopie von T1):")


def _g(v, g):
    return ("≥ " if g else "") + EV.ganz(v)


st.dataframe(
    [{"k": r["k"], "n": r["n"], "AHU": EV.ganz(r["AHU"]), "B1": _g(r["B1"], r["B1 Grenze"]), "B2": _g(r["B2"], r["B2 Grenze"]), "B3": _g(r["B3"], r["B3 Grenze"]),
      "B3 Kopie": _g(r["B3 Kopie"], r["B3 Kopie Grenze"])} for r in tab_h],
    hide_index=True, width="stretch",
)
st.caption("Bei der Gabel ist die Zahl der vollständigen Zuordnungen der ersten Ebene unter B2 und B3 genau k! (Test), das Backtracking probiert diese Äste einzeln durch, bevor es die verschiedene Gabel findet. "
           "B1 hängt von der Nummerierung ab (Wurzel von T1 ist Knoten 0): die Zeile zeigt ein festes Paar, kein Mittel.")

st.markdown("---")

# ====================================================================================================================== Grenzen

st.subheader("🚧 Wo die Annahmen enden")
fa = {z["n"]: z for z in T.lade()["falle"]}
r1 = lambda fam, pt, n: T.kosten_zelle(1, fam, pt, n)  # noqa: E731
zb = r1("Zufall", C.PAARTYPEN[0], 1024)
nb = r1("Zufall", C.PAARTYPEN[1], 1024)
sm = lambda z, s: ("≥ " if z[s]["grenze"] else "") + EV.ganz(round(z[s]["mittel"]))  # noqa: E731
st.markdown(
    f"""
| Annahme | Was passiert, wenn sie verletzt ist | Gemessen oder geprüft |
|---|---|---|
| **Die Wurzel darf an Knoten 0 hängen.** | Isomorphe Zufallspaare erscheinen verschieden: {fa[10]['falsch_knoten0']} von {fa[10]['paare']} bei n = 10, {fa[200]['falsch_knoten0']} von {fa[200]['paare']} bei n = 200 (eingefroren). | Experiment 1, Zentrum als Wurzel: 0 Fälle. |
| **Gleiche Gradfolge heißt gleiche Gestalt.** | Es gibt Bäume mit gleicher Gradfolge und verschiedener Gestalt (schon ab n = 6; Beispiel 2: n = 7). | Kanonformen verschieden (Beispiel 2). |
| **„Fast alle Bäume sind symmetrisch.“** | Gilt erst für große n; von n = 2 bis n = 6 hat jeder Baum eine Symmetrie, der Anteil ist 1. Beschriftet und unbeschriftet sinken und steigen nicht gleichmäßig mit n. | Exakt für n ≤ 100, Stichprobe für n bis 300 (Experiment 3). |
| **Backtracking ist billiger als AHU.** | Bei isomorphen Zufallspaaren mit n = 1024 braucht B2 ein Vielfaches der AHU-Schritte (Summenverhältnis {EV.dz(zb['B2']['verhaeltnis'], 1)} in Messreihe 1, Einheiten verschieden), bei nicht isomorphen liegen B1 bis B3 darunter; bei der Spinne ist es noch deutlicher (B1 beim Pfad auch). | Raster Experiment 4 in zwei Messreihen. |
| **Ein Filter hilft immer.** | Bei Zufallsbäumen spart der Größen- und Höhenfilter (B3) erst bei großen isomorphen Paaren (n = 1024, Messreihe 1: im Mittel {sm(zb, 'B3')} Schritte gegen {sm(zb, 'B1')} für B1 und {sm(zb, 'B2')} für B2). Bis n = 64 braucht B3 dort mehr Schritte als B1 und B2, bei nicht isomorphen Paaren in jeder gemessenen Größe (n = 1024: {sm(nb, 'B3')} gegen {sm(nb, 'B1')} und {sm(nb, 'B2')}). Bei nicht isomorphen Spinnen-Paaren versagt er. | Experiment 4 (zwei Messreihen) und 5. |
| **Die gebauten Härtefälle sind typisch.** | Gabel und Spinne sind absichtlich so gebaut, dass Grad, Eltern, Zentrum (und Höhe) nicht unterscheiden; sie sagen nichts über Zufallsbäume. | Ein festes Paar je k. |
| **Nur Breitensuche.** | Tiefensuche und „engstes Feld zuerst“ sind nicht gemessen; ihre Kosten auf den Härtefällen sind unbekannt. | Nicht gemessen. |
| **Schritte sind Zeit.** | Es sind keine Sekunden; verschiedene Verfahren zählen verschiedene Einheiten, Verhältnisse sind nur Größenordnungen. | Zählregeln in den Quelldateien und Tests. |
| **Der Zufallsbaum ist „der“ Zufallsbaum.** | Gemeint ist hier der gleichverteilt beschriftete Baum (Prüfer-Code). Rekursiv wachsende, Such- oder Galton-Watson-Bäume haben andere Formen; unbeschriftet gleichgewichtete Bäume sind nicht gemessen. | Zählweise in jedem Abschnitt genannt. |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Lesehilfe:** Ein Baum $T$ hat $n$ Knoten und $n-1$ Kanten ohne Kreis. Zwei Bäume sind **isomorph** ($T_1 \cong T_2$), wenn eine Umbenennung der Knoten die Kanten von $T_1$ in die von $T_2$ überführt.

| Symbol | Bedeutung |
|---|---|
| $\kappa(v)$ | Kanonform des Teilbaums unter $v$ (Klammerfolge) |
| $c_1,\dots,c_m$ | Kinder von $v$, nach $\kappa$ sortiert |
| $\mathrm{Aut}(T)$ | Gruppe der Umbenennungen, die $T$ nicht ändern |
| $m_F(v)$ | Zahl der Kinder von $v$ mit gleicher Form $F$ |
| $r(n)$, $t(n)$, $a(n)$ | Zahl der Wurzelbäume, der freien Bäume (Gestalten) und der asymmetrischen Gestalten mit $n$ Knoten |

**Kanonform** (Wurzel im Zentrum; bei zwei Zentren beide Hälften sortiert):

$$\kappa(v) = \bigl(\,\kappa(c_1)\,\kappa(c_2)\cdots\kappa(c_m)\,\bigr), \qquad \kappa(c_1) \le \kappa(c_2) \le \dots \le \kappa(c_m) \ \text{(lexikografisch)} .$$

**Isomorphie:**

$$T_1 \cong T_2 \iff \kappa(T_1) = \kappa(T_2) .$$

**Symmetrien und Beschriftungen:**

$$|\mathrm{Aut}(T)| = \prod_{v}\ \prod_{F} m_F(v)! \quad (\text{bei zwei gleichen Hälften} \times 2), \qquad \#\{T' \cong T\} = \frac{n!}{|\mathrm{Aut}(T)|} .$$

**Cayley, als Summe über die Gestalten:**

$$\sum_{T\ \text{Gestalt}} \frac{n!}{|\mathrm{Aut}(T)|} = n^{\,n-2} .$$

**Wurzelbäume** (Euler-Transformation) **und freie Bäume** (Otter):

$$r(n+1) = \frac1n \sum_{k=1}^{n} \Bigl(\sum_{d \mid k} d\, r(d)\Bigr)\, r(n-k+1) .$$

$$t(n) = r(n) - \sum_{i=1}^{\lceil n/2\rceil - 1} r(i)\, r(n-i) - [\,n \text{ gerade}\,] \binom{r(n/2)}{2} .$$

**Asymmetrische Wurzelbäume mit Höhe höchstens $h$** (die Kinder sind paarweise verschieden):

$$A_0(x) = x, \qquad A_h(x) = x \prod_{m \ge 1} \bigl(1 + x^m\bigr)^{[x^m] A_{h-1}(x)} .$$

Aus diesen Reihen entstehen $a(n)$ (ein Zentrum: Wurzel mit mindestens zwei Kindern der größten Höhe; zwei Zentren: zwei verschiedene asymmetrische Hälften gleicher Höhe) und damit die zwei Anteile:

$$\text{beschriftet: } 1 - \frac{n!\,a(n)}{n^{\,n-2}}, \qquad \text{unbeschriftet: } 1 - \frac{a(n)}{t(n)} .$$

**Literatur** (aus der Literatur, nur Zusammenfassungen gelesen, nicht die Originale): Aho, Hopcroft und Ullman (1974, The Design and Analysis of Computer Algorithms) zur Isomorphie von Wurzelbäumen in linearer Zeit
(mit Bucket-/Radix-Sortierung; hier ein Wörterbuch mit Vergleichssortierung, daher nicht die lineare Fassung); Otter (1948) zur Formel für $t(n)$; Prüfer (1918) und Cayley (1889) zum Zählen beschrifteter Bäume;
Pólya (1937) zu den erzeugenden Funktionen. Die Zählregeln, die Backtracking-Stufen, die Härtefälle Gabel und Spinne und alle Messungen sind eigene Umsetzungen.
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
