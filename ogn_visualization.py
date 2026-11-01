"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

import numpy as np
import plotly.graph_objects as go

import ogn_constants as C
from ogn_scenario import circle_layout


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=340):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.28), plot_bgcolor="rgba(0,0,0,0)")
    return lock_axes(fig)


def build_network(adj, provider):
    """Das Netz auf einem Kreis: Bereitsteller rot und groß, Mitfahrer grün; Kanten grau. Beschriftung = Knotennummer."""
    n = len(adj)
    pos = circle_layout(n)
    ex, ey = [], []
    for i in range(n):
        for j in range(i + 1, n):
            if adj[i, j] > 0:
                ex += [pos[i, 0], pos[j, 0], None]
                ey += [pos[i, 1], pos[j, 1], None]
    prov = np.asarray(provider, dtype=bool)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=ex, y=ey, mode="lines", line=dict(color=C.COLOR_EDGE, width=1), hoverinfo="skip", showlegend=False))
    for flag, name, color, size in ((True, "stellt bereit", C.COLOR_PROVIDER, 30), (False, "fährt mit", C.COLOR_FREE, 20)):
        idx = np.flatnonzero(prov == flag)
        fig.add_trace(go.Scatter(x=pos[idx, 0], y=pos[idx, 1], mode="markers+text", text=[str(i + 1) for i in idx], textposition="middle center", name=name,
                                 marker=dict(size=size, color=color, line=dict(color="rgba(0,0,0,0.3)", width=1)), hovertemplate="Knoten %{text}<extra>" + name + "</extra>"))
    fig.update_xaxes(visible=False, range=[-1.2, 1.2])
    fig.update_yaxes(visible=False, range=[-1.15, 1.15], scaleanchor="x", scaleratio=1)
    fig.update_layout(height=520, margin=dict(l=0, r=0, t=0, b=40), legend=dict(orientation="h", y=-0.02, x=0.5, xanchor="center"), plot_bgcolor="rgba(0,0,0,0)")
    return lock_axes(fig)


def build_size_histogram(sizes, chosen_size):
    """Zahl der Gleichgewichte je Größe |S| (Anzahl der Bereitsteller); die Größe des angezeigten Gleichgewichts ist rot."""
    values, counts = np.unique(np.asarray(sizes), return_counts=True)
    labels = [str(int(v)) for v in values]
    colors = [C.COLOR_PROVIDER if int(v) == int(chosen_size) else C.COLOR_FREE for v in values]
    fig = go.Figure(go.Bar(x=labels, y=[int(c) for c in counts], marker_color=colors, hovertemplate="%{x} Bereitsteller: %{y} Gleichgewichte<extra></extra>"))
    fig.update_xaxes(title_text="Bereitsteller im Gleichgewicht", type="category")
    fig.update_yaxes(title_text="Zahl der Gleichgewichte")
    return _base(fig, 280)


def build_selection_sweep(rows):
    """Verhältnis alpha/i über die Netzgröße: Median und 90-%-Quantil."""
    xs = [r["n"] for r in rows]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xs, y=[r["p90"] for r in rows], mode="lines+markers", name="90-%-Quantil", line=dict(color=C.COLOR_LINE2, dash="dot")))
    fig.add_trace(go.Scatter(x=xs, y=[r["median"] for r in rows], mode="lines+markers", name="Median", line=dict(color=C.COLOR_LINE, width=3)))
    fig.add_hline(y=1.0, line=dict(color="rgba(120,120,120,0.7)", dash="dash"))
    fig.update_xaxes(title_text="Betriebe n", tickvals=xs)
    fig.update_yaxes(title_text="größtes / kleinstes Gleichgewicht", rangemode="tozero")
    return _base(fig)


def build_dynamics(res):
    """Lage der von der Regel erreichten Gleichgewichte (0 = bestes, 1 = schlechtestes) als Balken, darüber der Anteil, der das beste trifft."""
    rows = res["rows"]
    labels = [r["label"] for r in rows]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=labels, y=[r["pos"] for r in rows], name="Lage (0 bestes, 1 schlechtestes)", marker_color=C.COLOR_FREE, hovertemplate="%{x}: Lage %{y:.2f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=labels, y=[r["hit"] / 100 for r in rows], mode="markers", name="trifft das beste (Anteil der Netze)", marker=dict(color=C.COLOR_PROVIDER, size=12, symbol="diamond"),
                             hovertemplate="%{x}: %{y:.0%} der Netze<extra></extra>"))
    fig.update_xaxes(type="category")
    fig.update_yaxes(range=[0, 1.02], title_text="Lage / Anteil")
    return _base(fig)


def build_substitute(x):
    """Aufwand je Betrieb im Gleichgewicht der kontinuierlichen Fassung; Betriebe mit Aufwand null fahren mit."""
    labels = [str(i + 1) for i in range(len(x))]
    colors = [C.COLOR_PROVIDER if v > 1e-9 else C.COLOR_FREE for v in x]
    fig = go.Figure(go.Bar(x=labels, y=[float(v) for v in x], marker_color=colors, hovertemplate="Knoten %{x}: %{y:.3f}<extra></extra>"))
    fig.update_xaxes(title_text="Betrieb", type="category")
    fig.update_yaxes(title_text="Aufwand", rangemode="tozero")
    return _base(fig, 300)


def build_substitute_sweep(rows):
    """Anteil der Netze mit genau einem Gleichgewicht über q = δ·|λ_min| (Band = Minimum bis Maximum über die Seeds)."""
    xs = [r["q"] for r in rows]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xs + xs[::-1], y=[r["high"] for r in rows] + [r["low"] for r in rows][::-1], mode="lines", fill="toself", fillcolor="rgba(76,120,168,0.18)", line=dict(width=0),
                             hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter(x=xs, y=[r["unique"] for r in rows], mode="lines+markers", name="Anteil eindeutiger Netze", line=dict(color=C.COLOR_LINE, width=3)))
    fig.add_vline(x=1.0, line=dict(color=C.COLOR_PROVIDER, dash="dash"), annotation_text="Schwelle q = 1", annotation_position="top right")
    fig.update_xaxes(title_text="q = δ·|λ_min|", tickvals=xs)
    fig.update_yaxes(title_text="Netze mit genau einem Gleichgewicht (%)", range=[0, 102])
    return _base(fig)


def build_simultaneous(path):
    """Zahl der Bereitsteller je Schritt bei gleichzeitiger bester Antwort (höchstens die ersten 16 Schritte)."""
    counts = [int(np.asarray(s).sum()) for s in path[:17]]
    fig = go.Figure(go.Scatter(x=list(range(len(counts))), y=counts, mode="lines+markers", line=dict(color=C.COLOR_LINE2, width=2), name="Bereitsteller"))
    fig.update_xaxes(title_text="Schritt", dtick=1)
    fig.update_yaxes(title_text="Bereitsteller", rangemode="tozero")
    return _base(fig, 240)
