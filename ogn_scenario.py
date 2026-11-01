"""Szenario: synthetische Betriebsnetze (nur numpy). Zufall nur über den übergebenen Generator, nie über `hash()`.

Drei ungerichtete Netzarten (Zufall, skalenfrei, Kleinwelt). Wortgleich aus `netzwerkspiel-demo` (nws_scenario.py) übernommen, damit sich die Befunde beider Stücke
auf dieselben Netze beziehen; das gerichtete Netz wird hier nicht benutzt. Keine Personen-, Firmen- oder Bankdaten."""

from dataclasses import dataclass

import numpy as np

import ogn_constants as C


@dataclass(frozen=True, eq=False)
class Network:
    adj: np.ndarray      # n x n, Einträge 0/1, Diagonale 0; ungerichtet: symmetrisch
    kind: str            # "zufall" | "skalenfrei" | "kleinwelt" | "gerichtet"
    directed: bool = False

    @property
    def n(self) -> int:
        return len(self.adj)


def random_graph(n: int, rng: np.random.Generator, p: float = C.P_RANDOM) -> np.ndarray:
    """Gilbert-Zufallsnetz: jede der n(n-1)/2 möglichen Kanten unabhängig mit Wahrscheinlichkeit p."""
    upper = np.triu(rng.random((n, n)) < p, 1)
    a = upper.astype(float)
    return a + a.T


def scale_free_graph(n: int, rng: np.random.Generator, m: int = C.BA_M) -> np.ndarray:
    """Preferential Attachment: Start mit dem vollständigen Netz auf m + 1 Knoten, jeder neue Knoten setzt m Kanten
    zu verschiedenen alten Knoten, gezogen proportional zu deren Grad."""
    if n < m + 1:
        raise ValueError(f"n = {n} ist kleiner als m + 1 = {m + 1}")
    a = np.zeros((n, n))
    a[: m + 1, : m + 1] = 1.0 - np.eye(m + 1)
    for v in range(m + 1, n):
        deg = a[:v, :v].sum(axis=1)
        targets = rng.choice(v, size=m, replace=False, p=deg / deg.sum())
        a[v, targets] = 1.0
        a[targets, v] = 1.0
    return a


def small_world_graph(n: int, rng: np.random.Generator, k: int = C.WS_K, beta: float = C.WS_BETA) -> np.ndarray:
    """Ringgitter (jeder Knoten mit k/2 Nachbarn je Seite); jede Ringkante wird mit Wahrscheinlichkeit beta an einem Ende
    auf einen zufälligen anderen Knoten umgehängt (kein Eigenschleife, keine Doppelkante)."""
    if n <= k:
        raise ValueError(f"n = {n} muss größer als k = {k} sein")
    a = np.zeros((n, n))
    ring = [(i, (i + d) % n) for d in range(1, k // 2 + 1) for i in range(n)]
    for i, j in ring:
        a[i, j] = a[j, i] = 1.0
    for i, j in ring:
        flip = rng.random() < beta
        if not flip:
            continue
        free = np.flatnonzero((a[i] == 0) & (np.arange(n) != i))
        if len(free) == 0:
            continue
        w = int(rng.choice(free))
        a[i, j] = a[j, i] = 0.0
        a[i, w] = a[w, i] = 1.0
    return a


def directed_graph(n: int, rng: np.random.Generator, p: float = C.P_DIRECTED) -> np.ndarray:
    """Zufälliges gerichtetes Netz: Eintrag [i, j] = 1, wenn j an i liefert (Zeile = Abnehmer, Spalte = Lieferant)."""
    a = (rng.random((n, n)) < p).astype(float)
    np.fill_diagonal(a, 0.0)
    return a


def graph_from_rng(kind: str, n: int, rng: np.random.Generator) -> np.ndarray:
    """Ein Netz der Art `kind` aus dem übergebenen Generator (für Sweeps: viele Netze aus einem Seed)."""
    if kind == "zufall":
        return random_graph(n, rng)
    if kind == "skalenfrei":
        return scale_free_graph(n, rng)
    if kind == "kleinwelt":
        return small_world_graph(n, rng)
    if kind == "gerichtet":
        return directed_graph(n, rng)
    raise ValueError(f"unbekannte Netzart {kind!r}")


def make_network(kind: str, n: int, seed: int) -> Network:
    """Deterministisch aus (kind, n, seed): gleiche Eingabe, gleiches Netz."""
    return Network(graph_from_rng(kind, n, np.random.default_rng(seed)), kind, directed=(kind == "gerichtet"))


def sweep_networks(kind: str, n: int, seed: int, count: int):
    """`count` Netze der Art `kind` aus einem Seed (feste Folge): Grundlage aller Sweeps."""
    rng = np.random.default_rng(seed)
    return [graph_from_rng(kind, n, rng) for _ in range(count)]


def circle_layout(n: int) -> np.ndarray:
    """Knoten gleichmäßig auf dem Kreis, Knoten 0 oben, im Uhrzeigersinn; für Darstellung, ohne Zufall."""
    angle = np.pi / 2 - 2 * np.pi * np.arange(n) / max(n, 1)
    return np.column_stack([np.cos(angle), np.sin(angle)])
