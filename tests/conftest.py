"""Gemeinsame Fixtures: die Mini-Instanzen, an denen jede Einheit von Hand geprüft wird (DEMO-PLAYBOOK §1b)."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def from_edges(n, edges):
    a = np.zeros((n, n))
    for i, j in edges:
        a[i, j] = a[j, i] = 1.0
    return a


@pytest.fixture
def path3():
    """Weg 0 - 1 - 2. Maximale unabhängige Mengen: {1} (Maske 2, Größe 1) und {0, 2} (Maske 5, Größe 2): i = 1, alpha = 2."""
    return from_edges(3, [(0, 1), (1, 2)])


@pytest.fixture
def star5():
    """Stern mit Mitte 0 und 4 Blättern. Maximale unabhängige Mengen: {0} (Maske 1) und die vier Blätter (Maske 30): i = 1, alpha = 4."""
    return from_edges(5, [(0, 1), (0, 2), (0, 3), (0, 4)])


@pytest.fixture
def triangle():
    """Dreieck: drei Gleichgewichte der Größe 1 (jeder allein)."""
    return from_edges(3, [(0, 1), (1, 2), (0, 2)])


@pytest.fixture
def cycle5():
    """Kreis mit 5 Knoten: genau die fünf nicht benachbarten Paare sind maximale unabhängige Mengen, i = alpha = 2."""
    return from_edges(5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)])


@pytest.fixture
def pair():
    """Ein Paar von Nachbarn: Gleichgewichte {0} und {1}; kontinuierlich bei delta = 2 drei Gleichgewichte (1/3, 1/3), (1, 0), (0, 1)."""
    return from_edges(2, [(0, 1)])
