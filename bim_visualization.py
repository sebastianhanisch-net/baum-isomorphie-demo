"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

import math

import plotly.graph_objects as go
from plotly.subplots import make_subplots

import bim_constants as C
from bim_algorithm import bfs_ordnung

STUFENFARBE = {"AHU": C.COLOR_AHU, "B1": C.COLOR_B1, "B2": C.COLOR_B2, "B3": C.COLOR_B3}
STUFENNAME = {"AHU": "AHU", "B1": "Backtracking B1", "B2": "Backtracking B2", "B3": "Backtracking B3"}


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=360, legend=True):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=30, b=10), plot_bgcolor="rgba(0,0,0,0)", showlegend=legend, legend=dict(orientation="h", y=-0.25))
    return lock_axes(fig)


def baum_layout(adj, wurzel):
    """Koordinaten (x, y) je Knoten: Tiefe senkrecht (Wurzel oben), Blätter nebeneinander, innere Knoten über der Mitte ihrer Kinder. Rückgabe (x, y, Kanten)."""
    ordnung, eltern = bfs_ordnung(adj, wurzel)
    kinder = {u: [] for u in ordnung}
    tiefe = {wurzel: 0}
    for u in ordnung[1:]:
        kinder[eltern[u]].append(u)
        tiefe[u] = tiefe[eltern[u]] + 1
    x = {}
    zaehler = [0]
    stapel = [(wurzel, False)]
    while stapel:                                  # iterativ: erst die Kinder, dann der Knoten
        u, fertig = stapel.pop()
        if fertig:
            if kinder[u]:
                x[u] = sum(x[c] for c in kinder[u]) / len(kinder[u])
            else:
                x[u] = float(zaehler[0])
                zaehler[0] += 1
        else:
            stapel.append((u, True))
            for c in reversed(kinder[u]):
                stapel.append((c, False))
    y = {u: -float(tiefe[u]) for u in ordnung}
    kanten = [(eltern[u], u) for u in ordnung[1:]]
    return x, y, kanten


def _baum_trace(fig, adj, wurzel, zentren, gewaehlt, row, col):
    x, y, kanten = baum_layout(adj, wurzel)
    ex, ey = [], []
    for a, b in kanten:
        ex += [x[a], x[b], None]
        ey += [y[a], y[b], None]
    fig.add_trace(go.Scatter(x=ex, y=ey, mode="lines", line=dict(color="rgba(120,120,120,0.8)", width=2), hoverinfo="skip", showlegend=False), row=row, col=col)
    gruppen = (("Zentrum", C.COLOR_ZENTRUM, [v for v in x if v in zentren]), ("gewählte Wurzel", C.COLOR_WURZEL, [v for v in x if v == gewaehlt and v not in zentren]),
               ("anderer Knoten", C.COLOR_KNOTEN, [v for v in x if v not in zentren and v != gewaehlt]))
    for name, farbe, auswahl in gruppen:
        if not auswahl:
            continue
        fig.add_trace(go.Scatter(
            x=[x[v] for v in auswahl], y=[y[v] for v in auswahl], mode="markers+text", text=[str(v) for v in auswahl], textposition="middle center", textfont=dict(color="white", size=13),
            marker=dict(size=30, color=farbe, line=dict(color="white", width=1)), name=name, legendgroup=name, showlegend=(col == 1),
            hovertemplate="Knoten %{text}<extra>" + name + "</extra>"), row=row, col=col)
    return x, y


def build_baumpaar(w):
    """Beide Bäume nebeneinander. Gezeichnet wird am gewählten Aufhängeknoten (bei „Zentrum“ am ersten Zentrum); Zentren grün, die gewählte Wurzel orange."""
    fig = make_subplots(rows=1, cols=2, subplot_titles=(f"Baum 1 ({w.n1} Knoten)", f"Baum 2 ({w.n2} Knoten)"))
    breite, tiefe = 1.0, 1.0
    for col, (adj, zentren, gew) in enumerate(((w.adj1, w.zentren1, w.w1), (w.adj2, w.zentren2, w.w2)), start=1):
        wurzel = gew if gew is not None else zentren[0]
        x, y = _baum_trace(fig, [list(a) for a in adj], wurzel, set(zentren), gew, 1, col)
        breite = max(breite, max(x.values()) - min(x.values()) + 1.6)
        tiefe = max(tiefe, -min(y.values()) + 1.4)
        fig.update_xaxes(visible=False, range=[min(x.values()) - 0.8, max(x.values()) + 0.8], row=1, col=col)
        fig.update_yaxes(visible=False, range=[min(y.values()) - 0.7, 0.7], row=1, col=col)
    return _base(fig, height=int(max(300, 80 * tiefe + 100)))


def build_zaehlen(zeilen):
    """Gestalten t(n) (Balken) gegen n^(n−2)/n! (Linie): so viele Gestalten gäbe es, wenn jede Gestalt n! verschiedene Beschriftungen hätte (log-Achse)."""
    ns = [z["n"] for z in zeilen]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=ns, y=[z["gestalten"] for z in zeilen], marker_color=C.COLOR_ZENTRUM, name="Gestalten t(n) (Otter)", hovertemplate="n = %{x}: %{y} Gestalten<extra></extra>"))
    fig.add_trace(go.Scatter(x=ns, y=[z["beschriftet"] / math.factorial(z["n"]) for z in zeilen], mode="lines+markers", line=dict(color=C.COLOR_WURZEL, width=2),
                             name="n^(n−2) / n!", hovertemplate="n = %{x}: %{y:.3g}<extra></extra>"))
    fig.update_yaxes(type="log", title_text="Anzahl (logarithmisch)")
    fig.update_xaxes(title_text="Knoten n", dtick=2 if len(ns) > 12 else 1)
    return _base(fig, height=320)


def build_symmetrie(kurve, a):
    """Beide Anteile mit Symmetrie über n (exakt) und die Stichprobe beim gewählten n."""
    ns = [r[0] for r in kurve]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=ns, y=[r[1] for r in kurve], mode="lines", line=dict(color=C.COLOR_ZENTRUM, width=2), name="beschriftet (jeder benannte Baum gleich wahrscheinlich)",
                             hovertemplate="n = %{x}: %{y:.4f}<extra>beschriftet</extra>"))
    fig.add_trace(go.Scatter(x=ns, y=[r[2] for r in kurve], mode="lines", line=dict(color=C.COLOR_B3, width=2), name="unbeschriftet (jede Gestalt gleich wichtig)",
                             hovertemplate="n = %{x}: %{y:.4f}<extra>unbeschriftet</extra>"))
    fig.add_trace(go.Scatter(x=[a["n"]], y=[a["stichprobe"]], mode="markers", marker=dict(size=12, color=C.COLOR_WURZEL, symbol="diamond"), name="Stichprobe beim gewählten n",
                             hovertemplate="Stichprobe: %{y:.3f}<extra></extra>"))
    fig.update_yaxes(title_text="Anteil mit Symmetrie", range=[0, 1.04])
    fig.update_xaxes(title_text="Knoten n")
    return _base(fig, height=340)


def build_kosten_reihe(reihen, familie, paartyp, n_gewaehlt):
    """Mittel der Schritte über n aus den eingefrorenen Messreihen (Linie: Reihe 1, Kreuze: Reihe 2). Wo Paare die Grenze erreichten, ist das Mittel eine Untergrenze (steht im Hover)."""
    fig = go.Figure()
    for v in ("AHU", "B1", "B2", "B3"):
        for reihe, stil in ((1, "lines"), (2, "markers")):
            pts = reihen[reihe][v]
            if not pts:
                continue
            fig.add_trace(go.Scatter(
                x=[p[0] for p in pts], y=[p[1] for p in pts], mode="lines+markers" if stil == "lines" else "markers", name=STUFENNAME[v] if reihe == 1 else f"{STUFENNAME[v]} (Reihe 2)",
                showlegend=(reihe == 1), legendgroup=v, line=dict(color=STUFENFARBE[v], width=2),
                marker=dict(color=STUFENFARBE[v], symbol="circle" if reihe == 1 else "x", size=7 if reihe == 1 else 9, line=dict(width=1.5, color=STUFENFARBE[v]),
                            opacity=1.0 if reihe == 2 else 0.9), customdata=[[p[2], p[3]] for p in pts],
                hovertemplate=f"{STUFENNAME[v]}, Reihe {reihe}: n = %{{x}}, Mittel %{{y:.0f}} (Grenze bei %{{customdata[0]}} von %{{customdata[1]}} Paaren)<extra></extra>"))
    fig.add_vline(x=n_gewaehlt, line=dict(color="rgba(120,120,120,0.6)", dash="dot"), annotation_text="gewähltes n", annotation_position="top left")
    fig.update_xaxes(type="log", title_text="Knoten n (Spinne: tatsächliche Knotenzahl)")
    fig.update_yaxes(type="log", title_text="Schritte je Paar (Mittel, Einheit je Verfahren verschieden)")
    return _base(fig, height=380)


def build_haerte(zeilen, typ, k_gewaehlt):
    """Schritte über k: AHU und Backtracking B1 bis B3 (Grenze 3.000.000 in der Tabelle; Werte an der Grenze als Untergrenze mit offenem Punkt)."""
    fig = go.Figure()
    for v in ("AHU", "B1", "B2", "B3"):
        ys = [z[v] for z in zeilen]
        grenze = [False if v == "AHU" else z[f"{v} Grenze"] for z in zeilen]
        fig.add_trace(go.Scatter(x=[z["k"] for z in zeilen], y=ys, mode="lines+markers", name=STUFENNAME[v], line=dict(color=STUFENFARBE[v], width=2),
                                 marker=dict(size=8, color=[("rgba(0,0,0,0)" if g else STUFENFARBE[v]) for g in grenze], line=dict(color=STUFENFARBE[v], width=2)),
                                 customdata=[["mindestens" if g else "gemessen"] for g in grenze], hovertemplate=f"{STUFENNAME[v]}: k = %{{x}}, %{{y:,.0f}} Schritte (%{{customdata[0]}})<extra></extra>"))
    fig.add_vline(x=k_gewaehlt, line=dict(color="rgba(120,120,120,0.6)", dash="dot"), annotation_text="gewähltes k", annotation_position="top left")
    fig.update_yaxes(type="log", title_text=f"Schritte bis zur Antwort ({'Gabel' if typ == 'Gabel' else 'Spinne'}; offen = Grenze erreicht)")
    fig.update_xaxes(title_text="k (Äste bzw. Beine)", dtick=1)
    return _base(fig, height=360)


def build_falle(zeilen):
    """Anteil isomorpher Paare, die mit der Wurzel an Knoten 0 verschiedene Formen geben, gegen die Wurzel im Zentrum."""
    fig = go.Figure()
    ns = [f"n = {z['n']}" for z in zeilen]
    fig.add_trace(go.Bar(x=ns, y=[z["falsch_knoten0"] / z["paare"] for z in zeilen], marker_color=C.COLOR_B1, name="Wurzel Knoten 0",
                         hovertemplate="%{x}: %{y:.3f} der isomorphen Paare erscheinen verschieden<extra></extra>"))
    fig.add_trace(go.Bar(x=ns, y=[z["falsch_zentrum"] / z["paare"] for z in zeilen], marker_color=C.COLOR_ZENTRUM, name="Wurzel im Zentrum",
                         hovertemplate="%{x}: %{y:.3f}<extra></extra>"))
    fig.update_yaxes(title_text="Anteil falsch „verschieden“", range=[0, 1.05])
    fig.update_layout(barmode="group")
    return _base(fig, height=280)
