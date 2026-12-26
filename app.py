"""Öffentliche Güter im Netz: wer trägt bei, wer fährt mit? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Zweites Stück der Reihe „Spiele auf Netzen“: Ein Gemeinschaftsgut, das jeder Betrieb selbst bereitstellen oder bei einem bereitstellenden Nachbarn mitnutzen kann
(Best Shot). Die Gleichgewichte sind die maximalen unabhängigen Mengen des Netzes; die Demo zeigt, wie viel an der Gleichgewichtsauswahl hängt.

Lauffähig mit: streamlit run app.py
"""

import numpy as np
import streamlit as st

import ogn_algorithm as A
import ogn_constants as C
from ogn_evaluation import (
    Settings,
    analyse,
    analyse_substitute,
    sweep_dynamics,
    sweep_selection,
    sweep_substitute,
    verdict_pick,
    verdict_selection,
    verdict_substitute,
    verdict_sweep_dynamics,
    verdict_sweep_selection,
    verdict_sweep_substitute,
)
from ogn_layout import dunkles_design, kopf_css
from ogn_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)
from ogn_visualization import (
    build_dynamics,
    build_network,
    build_selection_sweep,
    build_simultaneous,
    build_size_histogram,
    build_substitute,
    build_substitute_sweep,
)

st.set_page_config(page_title="Öffentliche Güter im Netz – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _analysis(settings):
    return analyse(settings)


@st.cache_data(show_spinner=False)
def _substitute(settings):
    return analyse_substitute(settings)


@st.cache_data(show_spinner=False)
def _sweep_selection(kind):
    return sweep_selection(kind)


@st.cache_data(show_spinner=False)
def _sweep_dynamics(kind):
    return sweep_dynamics(kind)


@st.cache_data(show_spinner="Rechne die Gleichgewichte aller Stützmengen …")
def _sweep_substitute(kind):
    return sweep_substitute(kind)


def _de(v, d=2):
    return f"{v:.{d}f}".replace(".", ",")


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in ogn_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🤝 Öffentliche Güter im Netz: wer trägt bei, wer fährt mit?")
st.markdown(
    """
Ein **Gemeinschaftsgut** (eine Rampe, ein Zollzugang, ein Tracking-Dienst) kann jeder Betrieb **selbst bereitstellen** oder bei einem **bereitstellenden Nachbarn mitnutzen**. Im **Gleichgewicht** stellt kein Betrieb bereit,
der einen bereitstellenden Nachbarn hat, und jeder hat entweder selbst oder über einen Nachbarn Zugang: Das sind genau die **maximalen unabhängigen Mengen** des Netzes. Davon gibt es meist viele, und sie sind
**nicht gleich gut**. Die Demo zeigt, wie viel an der **Gleichgewichtsauswahl** hängt, welches Gleichgewicht eine einfache Dynamik erreicht (die **Hubs** sollten beitragen) und was bei **Substituten** passiert.
Zweites Stück der Reihe **Spiele auf Netzen**; die Netze sind synthetisch, es gibt keine Daten echter Betriebe.

Weiter unten: drei Abschnitte **🔬 Experiment**, **🚧 Wo die Annahmen enden** und der Expander **📐 Mathematische Formulierung**.
"""
)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/trittbrettfahrer-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Manche Güter nützen nicht nur dem, der sie bezahlt: Eine Laderampe oder eine lange Leiter dürfen auch die Nachbarn mitbenutzen. Wer mitnutzt, ohne zu bezahlen, heißt **Trittbrettfahrer**. **Stabil** ist eine Verteilung, in der niemand allein etwas ändern will: Keiner bezahlt, dessen Nachbar schon bezahlt, und jeder hat selbst oder nebenan Zugang.

In einem Netz gibt es dafür meist **mehrere Lösungen**, mit verschieden vielen Bezahlern. Die Demo zeigt, wie weit sie auseinanderliegen, welche einfache Regeln erreichen und was passiert, wenn das Gut des Nachbarn das eigene nur teilweise ersetzt. Alle Netze sind erzeugt, es gibt keine Daten echter Betriebe.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/trittbrettfahrer-erklaert.html)
        """
    )
# erklaerseite:einfach:end

with st.expander("So funktioniert das Spiel", expanded=True):
    st.markdown(
        """
1. **Das Spiel.** Jeder Betrieb wählt: *bereitstellen* (Kosten $c < 1$, Nutzen 1) oder *mitfahren* (Nutzen 1, wenn mindestens ein Nachbar bereitstellt; sonst nichts).
2. **Das Gleichgewicht.** Bereitstellen lohnt genau dann, wenn kein Nachbar bereitstellt. Ein Gleichgewicht ist daher eine Menge $S$ von Bereitstellern, in der niemand einen bereitstellenden Nachbarn hat und jeder Nichtbereitsteller einen: eine **maximale unabhängige Menge**. Die Wohlfahrt ist $n - c\\,|S|$.
3. **Die Auswahl.** Das beste Gleichgewicht ist die kleinste solche Menge (Größe $i$), das schlechteste die größte ($\\alpha$). Die Zahl der Gleichgewichte kann exponentiell mit $n$ wachsen; hier wird bis $n = 30$ alles aufgezählt.
4. **Substitute.** In der kontinuierlichen Fassung $x_i = \\max(0, 1 - \\delta \\sum_j a_{ij} x_j)$ ist das Gleichgewicht für $q = \\delta |\\lambda_{\\min}| < 1$ eindeutig; darüber nicht mehr zwingend.
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Netz**")
    kind = st.radio("Netzart", C.KINDS, key="kind_radio", format_func=lambda k: C.KIND_LABEL[k], help="Wie die Verbindungen zwischen den Betrieben entstehen.")
    n = st.slider("Betriebe n", *bounds("n_slider"), key="n_slider", help="Wie viele Betriebe im Netz sind. Alle Gleichgewichte werden aufgezählt.")
    seed = st.number_input("Zufalls-Seed des Netzes", *bounds("seed_input"), key="seed_input", step=1)
    st.markdown("**Spiel**")
    cost = st.slider("Kosten c der Bereitstellung", *bounds("cost_slider"), key="cost_slider", step=C.COST_STEP, help="Kosten im Verhältnis zum Nutzen 1; sie ändern die Gleichgewichte nicht, nur die Wohlfahrt.")
    pick = st.radio("Angezeigtes Gleichgewicht", C.PICKS, key="pick_radio", format_func=lambda k: C.PICK_LABEL[k], help="Welches der Gleichgewichte im Netz oben gezeigt wird.")
    q = st.slider("Substitute: q = δ·|λ_min|", *bounds("q_slider"), key="q_slider", step=C.Q_STEP, help="Stärke der Substitution im kontinuierlichen Spiel (Experiment 3); Schwelle bei q = 1.")
    st.button("🎲 Neues Netz generieren", width="stretch", on_click=randomize_seed)

sync_query_params({"kind_radio": kind, "n_slider": int(n), "cost_slider": round(float(cost), 2), "pick_radio": pick, "q_slider": round(float(q), 2), "seed_input": int(seed)})

settings = Settings(kind, int(n), round(float(cost), 2), pick, round(float(q), 2), int(seed))
a = _analysis(settings)
adj = a.net.adj
chosen_k = int(a.chosen.sum())

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Gleichgewichte im Netz", f"{len(a.masks)}", delta=f"{a.best} bis {a.worst} Bereitsteller", delta_color="off")
m2.metric("Bereitsteller im angezeigten", f"{chosen_k}", delta=f"{settings.n - chosen_k} fahren mit", delta_color="off")
w_chosen = A.welfare(settings.n, settings.cost, chosen_k)
w_best = A.welfare(settings.n, settings.cost, a.best)
m3.metric("Wohlfahrt n − c·|S|", _de(w_chosen), delta=f"{_de(w_chosen - w_best)} gegen das beste", delta_color="inverse" if w_chosen != w_best else "off")
m4.metric("Größtes gegen kleinstes", f"{_de(a.worst / a.best)}", delta=f"α = {a.worst}, i = {a.best}", delta_color="off")
st.plotly_chart(build_network(adj, a.chosen), width="stretch", key="main_chart")
check = "Der Prüfer bestätigt: kein Bereitsteller hat einen bereitstellenden Nachbarn, jeder Nichtbereitsteller hat einen." if a.chosen_ok else "FEHLER: das angezeigte Profil ist kein Gleichgewicht."
enum = f" Die Aufzählung aller 2^{settings.n} = {2 ** settings.n:,} Mengen ergibt dieselben {len(a.masks)} Gleichgewichte." .replace(",", ".") if a.enumeration_ok else ""
st.caption(f"Rot: stellt bereit, grün: fährt mit. {check}{enum}" + ("" if a.rounds is None else f" Die asynchrone Antwort brauchte {a.rounds} Runden."))
if not a.chosen_ok:
    st.error("Das angezeigte Profil ist kein Gleichgewicht.")

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage: Wie viel hängt davon ab, welches Gleichgewicht eintritt?")
kind_v, text_v = verdict_selection(len(a.masks), a.best, a.worst, settings.n, settings.cost)
getattr(st, kind_v)(text_v)
kind_p, text_p = verdict_pick(a)
getattr(st, kind_p)(text_p)

st.markdown("---")

# --- Experiment 1: Gleichgewichtsauswahl ------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 1: Gleichgewichtsauswahl – wie verschieden sind die Gleichgewichte?")
st.caption("Alle Gleichgewichte des gewählten Netzes nach Zahl der Bereitsteller (das angezeigte ist rot):")
st.plotly_chart(build_size_histogram(a.sizes, chosen_k), width="stretch", key="hist_chart")
rows_sel = _sweep_selection(settings.kind)
st.caption(f"Über {len(C.SWEEP_SEEDS)} feste Seeds mit je {C.SWEEP_NETS} Netzen der gewählten Art und fünf Größen: größtes gegen kleinstes Gleichgewicht.")
st.plotly_chart(build_selection_sweep(rows_sel), width="stretch", key="selection_sweep_chart")
kind_s, text_s = verdict_sweep_selection(rows_sel)
getattr(st, kind_s)(text_s)

st.markdown("---")

# --- Experiment 2: Dynamik ----------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 2: Welches Gleichgewicht entsteht?")
st.caption("Antworten die Betriebe nacheinander in zufälliger Reihenfolge, endet die Dynamik in jedem Netz in einem Gleichgewicht (Beweis im 📐-Expander). Gleichzeitiges Antworten ab dem leeren Netz zeigt hier die Zustandsfolge des gewählten Netzes:")
path, how, length = A.simultaneous_best_reply(adj, np.zeros(settings.n, dtype=bool))
st.plotly_chart(build_simultaneous(path), width="stretch", key="simultaneous_chart")
st.markdown(("Die gleichzeitige Antwort erreicht in diesem Netz ein Gleichgewicht." if how == "gleichgewicht"
             else f"**Zyklus der Länge {length}:** alle stellen bereit, dann alle mit bereitstellendem Nachbarn nicht, dann wieder … Es wird nie ein Gleichgewicht erreicht."))
res_dyn = _sweep_dynamics(settings.kind)
st.caption(f"Über {len(C.SWEEP_SEEDS)} feste Seeds mit je {C.SWEEP_NETS} Netzen der gewählten Art (n = {res_dyn['n']}): Lage der erreichten Gleichgewichte (0 = bestes, 1 = schlechtestes).")
st.plotly_chart(build_dynamics(res_dyn), width="stretch", key="dynamics_chart")
kind_d, text_d = verdict_sweep_dynamics(res_dyn)
getattr(st, kind_d)(text_d)

st.markdown("---")

# --- Experiment 3: Substitute -------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 3: Substitute kontinuierlich – wann ist das Gleichgewicht eindeutig?")
st.caption("Kontinuierliche Fassung: Jeder wählt $x_i \\ge 0$ mit $x_i = \\max(0, 1 - \\delta \\sum_j a_{ij} x_j)$; die Stärke ist $q = \\delta\\,|\\lambda_{\\min}|$ (Regler links).")
sub = _substitute(settings)
st.plotly_chart(build_substitute(sub.x), width="stretch", key="substitute_chart")
kind_u, text_u = verdict_substitute(sub)
getattr(st, kind_u)(text_u)
if not sub.ok:
    st.error("Die Koordinaten-Antwort hat kein Gleichgewicht erreicht.")
st.caption("Die Schwelle q = 1 lässt sich über viele Netze prüfen (Stützmengen-Aufzählung, n = 8; dauert einige Sekunden):")
if st.button("Anteil eindeutiger Netze berechnen", key="subst_sweep_btn"):
    st.session_state["subst_sweep_kind"] = settings.kind
if st.session_state.get("subst_sweep_kind") == settings.kind:
    rows_sub = _sweep_substitute(settings.kind)
    st.plotly_chart(build_substitute_sweep(rows_sub), width="stretch", key="substitute_sweep_chart")
    kind_w, text_w = verdict_sweep_substitute(rows_sub)
    getattr(st, kind_w)(text_w)

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was passiert, wenn sie verletzt ist | Wer setzt an |
|---|---|---|
| **Binäre Entscheidung, gleiche Kosten und gleicher Nutzen** | Mit unterschiedlichen Kosten ist nicht jedes Gleichgewicht gleich gut zu vergleichen; die Gleichgewichte bleiben aber die maximalen unabhängigen Mengen, solange c < 1. | – |
| **Jeder kennt seine Nachbarn und deren Wahl** | Ohne dieses Wissen spielen die Betriebe ein Spiel mit unvollständiger Information. | – |
| **Keine Verhandlung, keine Kostenteilung** | Wer bereitstellt, trägt die Kosten allein; Ausgleichszahlungen würden die Gleichgewichte verschieben. | Verhandeln-Linie |
| **Nur Substitute** | Bei Komplementen (Nachbarn erhöhen den Nutzen) gilt die Bedingung am größten Eigenwert: ist δ·λ_max < 1, gibt es genau ein Gleichgewicht. | Netzwerkspiel |
| **Kontinuierlich: bei q = 1 ein Kontinuum** | Bei δ = 1 bilden zwei Nachbarn mit $x_i + x_j = 1$ ein ganzes Kontinuum von Gleichgewichten; Aussagen über „hybride“ Gleichgewichte und ihre Stabilität macht die Demo deshalb nicht. | – |
| **Festes Netz** | Wer sich neu verbindet, ändert das Spiel: Das Netz entsteht hier nicht. | Netzbildung (Folgestück) |
| **Synthetische Netze, feste Parameter** | Die Quoten gelten für diese Netzarten bei den genannten n, nicht für echte Betriebe. | – |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/trittbrettfahrer-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind ein Netz von $n$ Betrieben mit der Verbindungsmatrix $A$ und die Kosten $c$ des Bereitstellens. Gesucht sind die Gleichgewichte: Mengen $S$ von Bereitstellern, aus denen niemand allein ausscheren und in die niemand allein eintreten will.

| Symbol | Bedeutung |
|---|---|
| $s_i$ | Wahl von Betrieb $i$: 1 = bereitstellen, 0 = mitnutzen |
| $u_i$ | Nutzen von Betrieb $i$ |
| $c$ | Kosten des Bereitstellens, bezogen auf den Nutzen 1 |
| $S$ | Menge der Bereitsteller |
| $i(G)$, $\alpha(G)$ | kleinste und größte Zahl der Bereitsteller in einem Gleichgewicht |
| $x_i$ | Aufwand von Betrieb $i$ in der stufenlosen Fassung |
| $\delta$ | Faktor, mit dem der Aufwand eines Nachbarn den eigenen ersetzt |
| $\lambda_{\min}(A)$ | kleinster Eigenwert der Verbindungsmatrix |
| $q$ | Stärke der Kopplung, $q = \delta\,|\lambda_{\min}(A)|$ |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/trittbrettfahrer-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(
        r"""
**Spiel (Best Shot).** Spieler $i = 1, \dots, n$ im Netz $A$ wählen $s_i \in \{0, 1\}$ (1 = bereitstellen). Nutzen $u_i = \max(s_i, \max_{j \sim i} s_j) - c\, s_i$ mit $0 < c < 1$.

**Gleichgewicht.** $s_i = 1$ ist eine beste Antwort genau dann, wenn kein Nachbar bereitstellt; $s_i = 0$ genau dann, wenn mindestens einer bereitstellt. Ein Profil ist daher ein Gleichgewicht genau dann, wenn $S = \{i : s_i = 1\}$ **unabhängig** (kein Paar von Nachbarn in $S$) und **dominierend** (jeder Betrieb außerhalb hat einen Nachbarn in $S$) ist, also eine **maximale unabhängige Menge**. Jedes Netz hat mindestens eine.

**Wohlfahrt und Auswahl.** Alle $n$ Betriebe haben Zugang, die Wohlfahrt ist $n - c\,|S|$. Das beste Gleichgewicht hat die Größe $i(G)$ (kleinste unabhängige dominierende Menge), das schlechteste $\alpha(G)$ (Unabhängigkeitszahl). Die Zahl der Gleichgewichte kann exponentiell mit $n$ wachsen (Bramoullé und Kranton 2007, nach Bramoullé, Kranton und D'Amours 2014). Das Verhältnis $\alpha / i$ misst das Auswahlproblem.

**Aufzählung.** Maximale unabhängige Mengen sind die maximalen Cliquen des Komplementnetzes (Bron–Kerbosch mit Pivot). Zur Kontrolle werden für $n \le 14$ alle $2^n$ Mengen geprüft.

**Dynamik.** Die asynchrone beste Antwort ($s_i \leftarrow 1 - \mathbb 1[\text{ein Nachbar stellt bereit}]$, Betriebe nacheinander) endet in jedem endlichen Netz in einem Gleichgewicht: Mit $e(S)$ als Zahl der Kanten innerhalb von $S$ erhöht jeder Wechsel die Größe $\Psi = |S|/2 - e(S)$ um mindestens $1/2$ (wer beginnt, hat keinen bereitstellenden Nachbarn; wer aufhört, hat mindestens einen), und es gibt nur endlich viele Profile. Die gleichzeitige Antwort ab dem leeren Netz läuft dagegen in jedem Netz mit mindestens einer Kante in einen Zyklus der Länge 2.

**Substitute (kontinuierlich).** $u_i = x_i - \tfrac12 x_i^2 - \delta\, x_i (Ax)_i$, beste Antwort $x_i = \max(0, 1 - \delta (Ax)_i)$. Das Spiel ist ein Potentialspiel mit $\Phi(x) = \sum_i x_i - \tfrac12 x^\top (I + \delta A)\, x$. Ist $I + \delta A$ positiv definit, also $\delta |\lambda_{\min}(A)| < 1$, ist $\Phi$ streng konkav und das Gleichgewicht eindeutig (Bramoullé, Kranton und D'Amours 2014, Satz 2; in regulären Netzen ist die Bedingung auch notwendig, Folgerung 1); darüber kann es mehrere geben.

**Literatur.** Gelesen: Bramoullé, Kranton, D'Amours: *Strategic Interaction and Networks.* American Economic Review 104(3), 2014, S. 898–930.
Nach dieser Arbeit zitiert, nicht selbst gelesen: Bramoullé, Kranton: *Public Goods in Networks.* Journal of Economic Theory 135(1), 2007, S. 478–494.
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Spiele auf Netzen: vom Netzspiel zur Netzbildung](https://sebastianhanisch.net/konzepte-spiele-auf-netzen.html)."
)
