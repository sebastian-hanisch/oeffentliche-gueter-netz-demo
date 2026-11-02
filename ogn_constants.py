"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets."""

KINDS = ("zufall", "skalenfrei", "kleinwelt")
KIND_LABEL = {"zufall": "Zufallsnetz", "skalenfrei": "Skalenfreies Netz (Hubs)", "kleinwelt": "Kleinwelt-Netz"}

# Welches Gleichgewicht die Ansicht zeigt (Auswahlregler)
PICKS = ("beste", "schlechteste", "async", "hubs")
PICK_LABEL = {
    "beste": "bestes Gleichgewicht (kleinste maximale unabhängige Menge)",
    "schlechteste": "schlechtestes Gleichgewicht (größte)",
    "async": "erreicht durch asynchrone beste Antwort",
    "hubs": "erreicht durch „Hubs zuerst“",
}

# Regler. Komplexität am Maximum: Bron-Kerbosch listet alle maximalen unabhängigen Mengen auf; ihre Zahl wächst exponentiell mit n
# (bei n = 22 im Kleinwelt-Netz einige Hundert, bei n = 30 einige Tausend; Aufzählung in Millisekunden, Worst-Case-Test in tests/test_edge_cases.py). Die Aufzählung aller 2^n Mengen (Prüfwert) läuft nur bis ENUM_MAX_N.
N_MIN, N_MAX, DEFAULT_N = 8, 30, 12
COST_MIN, COST_MAX, DEFAULT_COST, COST_STEP = 0.1, 0.9, 0.4, 0.1
Q_MIN, Q_MAX, DEFAULT_Q, Q_STEP = 0.2, 3.0, 0.8, 0.1
SEED_MAX, DEFAULT_SEED = 999999, 35
DEFAULT_KIND = "zufall"
DEFAULT_PICK = "beste"
ENUM_MAX_N = 14           # darüber keine Aufzählung aller 2^n Mengen (Prüfwert der App)
SUBST_MAX_N = 10          # Stützmengen-Aufzählung der Substitute-Gleichgewichte: 2^n Lösungen kleiner Gleichungssysteme

# Netzgeneratoren (feste Parameter wie in netzwerkspiel-demo, damit Befunde über dieselben Netze gelten)
P_RANDOM = 0.25
BA_M = 2
WS_K, WS_BETA = 4, 0.2
P_DIRECTED = 0.2          # nur vom wortgleich übernommenen Generator gebraucht

# Sweeps: feste Instanzen, nie ein einzelner Seed (DEMO-PLAYBOOK §4)
SWEEP_SEEDS = tuple(range(100000, 100005))
SWEEP_NETS = 40
SWEEP_N = (8, 12, 16, 20, 24)        # Instanzgrößen des Experiments zur Gleichgewichtsauswahl
DYN_N = 14                           # Größe der Netze im Dynamik-Experiment
SUBST_SWEEP_N = 8                    # Größe der Netze im Substitute-Experiment (Stützmengen-Aufzählung)
SUBST_NETS = 20                      # Netze je Seed im Substitute-Experiment
Q_SWEEP = (0.5, 0.9, 1.1, 1.5, 3.0)
TOL = 1e-9

COLOR_PROVIDER = "#c0392b"
COLOR_FREE = "#2F6B65"
COLOR_EDGE = "rgba(150,150,150,0.55)"
COLOR_LINE = "#4c78a8"
COLOR_LINE2 = "#e08a2c"

PRESETS = {
    "Standardfall (Voreinstellung)": {"kind": "zufall", "n": DEFAULT_N, "cost": DEFAULT_COST, "pick": "beste", "q": DEFAULT_Q, "seed": DEFAULT_SEED},
    "Schlechtestes Gleichgewicht": {"kind": "zufall", "n": DEFAULT_N, "cost": DEFAULT_COST, "pick": "schlechteste", "q": DEFAULT_Q, "seed": DEFAULT_SEED},
    "Skalenfreies Netz: Hubs tragen bei": {"kind": "skalenfrei", "n": 16, "cost": DEFAULT_COST, "pick": "hubs", "q": DEFAULT_Q, "seed": DEFAULT_SEED},
    "Kleinwelt: viele Gleichgewichte": {"kind": "kleinwelt", "n": 16, "cost": DEFAULT_COST, "pick": "async", "q": DEFAULT_Q, "seed": DEFAULT_SEED},
    "Substitute über der Schwelle": {"kind": "zufall", "n": DEFAULT_N, "cost": DEFAULT_COST, "pick": "beste", "q": 1.5, "seed": DEFAULT_SEED},
}
PRESET_HELP = {
    "Standardfall (Voreinstellung)": "Zufallsnetz mit 12 Betrieben: Das beste Gleichgewicht hat die wenigsten Bereitsteller.",
    "Schlechtestes Gleichgewicht": "Dasselbe Netz, aber das Gleichgewicht mit den meisten Bereitstellern: gleiche Regeln, höhere Kosten.",
    "Skalenfreies Netz: Hubs tragen bei": "Wenige Betriebe mit vielen Verbindungen: Tragen die Hubs bei, fahren ihre Nachbarn mit.",
    "Kleinwelt: viele Gleichgewichte": "Etwa die Hälfte der Betriebe hat denselben Grad, es gibt besonders viele Gleichgewichte; die asynchrone Antwort erreicht eines davon.",
    "Substitute über der Schwelle": "Kontinuierliches Spiel mit q = 1,5: Über der Schwelle q = 1 ist das Gleichgewicht nicht mehr in jedem Netz eindeutig.",
}
