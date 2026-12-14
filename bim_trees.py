"""Bäume als Nachbarlisten (Knoten 0 .. n-1): Prüfer-Decoder, Zufallsbäume, Umbenennen, benannte Familien (Pfad, Stern, Raupe, Spinne, Gabel), Zentrum.

Zählweise der Zufallsbäume: `zufallsbaum` zieht gleichverteilt unter allen n^(n-2) beschrifteten Bäumen (Prüfer-Code aus n-2 Würfen).
Der Prüfer-Decoder ist eine eigene Fassung; geprüft wird er gegen Handwerte (Baum zum Code (3,3,4,4) auf n = 6, 1296 verschiedene Bäume, encode(decode(c)) = c in
tests/test_trees.py), nicht gegen eine Quelldatei einer anderen Demo."""

import heapq


def adj_aus_kanten(n, kanten):
    """Nachbarlisten aus einer Kantenliste auf den Knoten 0..n-1."""
    adj = [[] for _ in range(n)]
    for u, v in kanten:
        adj[u].append(v)
        adj[v].append(u)
    return adj


def kanten_aus_adj(adj):
    """Kanten (u, w) mit u < w, aufsteigend sortiert."""
    return sorted((u, w) for u in range(len(adj)) for w in adj[u] if u < w)


def ist_baum(adj):
    """Zusammenhängend und n-1 Kanten (n >= 1)."""
    n = len(adj)
    if n == 0 or sum(len(a) for a in adj) != 2 * (n - 1):
        return False
    gesehen = {0}
    stapel = [0]
    while stapel:
        u = stapel.pop()
        for w in adj[u]:
            if w not in gesehen:
                gesehen.add(w)
                stapel.append(w)
    return len(gesehen) == n


def pruefer_decode(code, n):
    """Kanten des Baums zum Prüfer-Code `code` (n-2 Einträge aus 0..n-1): Schritt i verbindet das kleinste Blatt (Grad 1, noch nicht entfernt) mit code[i];
    zuletzt werden die zwei übrigen Blätter verbunden. n = 1: keine Kante, n = 2: leerer Code, eine Kante."""
    if n < 1:
        raise ValueError("n muss mindestens 1 sein")
    if n == 1:
        if len(code) != 0:
            raise ValueError("n = 1 hat keinen Code")
        return []
    if len(code) != n - 2 or any(not 0 <= c < n for c in code):
        raise ValueError("kein gültiger Prüfer-Code")
    grad = [1] * n
    for c in code:
        grad[c] += 1
    blaetter = [v for v in range(n) if grad[v] == 1]
    heapq.heapify(blaetter)
    kanten = []
    for c in code:
        v = heapq.heappop(blaetter)
        kanten.append((v, c))
        grad[c] -= 1
        if grad[c] == 1:
            heapq.heappush(blaetter, c)
    kanten.append((heapq.heappop(blaetter), heapq.heappop(blaetter)))
    return kanten


def zufallscode(rng, n):
    """n-2 gleichverteilte Würfe aus 0..n-1 (leer für n <= 2)."""
    return [rng.below(n) for _ in range(max(n - 2, 0))]


def zufallsbaum(rng, n):
    """Gleichverteilter beschrifteter Baum (Zählweise (i)): Nachbarlisten und der Prüfer-Code, aus dem er entsteht."""
    code = zufallscode(rng, n)
    return code, adj_aus_kanten(n, pruefer_decode(code, n))


def umbenennen(adj, rng):
    """Dieselbe Gestalt mit anderen Knotennamen (zufällige Umnummerierung, Nachbarlisten gemischt: kein Baum zeigt, wo er herkommt)."""
    n = len(adj)
    perm = list(range(n))
    rng.shuffle(perm)
    neu = [[] for _ in range(n)]
    for u in range(n):
        for w in adj[u]:
            neu[perm[u]].append(perm[w])
    for a in neu:
        rng.shuffle(a)
    return neu


def umbenennen_mit(adj, perm):
    """Umnummerierung mit fester Zuordnung `perm` (Knoten u heißt danach perm[u]); Nachbarlisten aufsteigend."""
    neu = [[] for _ in adj]
    for u in range(len(adj)):
        for w in adj[u]:
            neu[perm[u]].append(perm[w])
    for a in neu:
        a.sort()
    return neu


def pfad(n):
    return adj_aus_kanten(n, [(i, i + 1) for i in range(n - 1)])


def stern(n):
    return adj_aus_kanten(n, [(0, i) for i in range(1, n)])


def raupe(rueckgrat, blaetter):
    """Rückgrat 0..rueckgrat-1; am Knoten i hängen blaetter[i] Blätter."""
    kanten = [(i, i + 1) for i in range(rueckgrat - 1)]
    nxt = rueckgrat
    for i in range(rueckgrat):
        for _ in range(blaetter[i]):
            kanten.append((i, nxt))
            nxt += 1
    return adj_aus_kanten(nxt, kanten)


def spinne(beine):
    """Nabe 0 mit Beinen der angegebenen Längen (jedes Bein ein Pfad)."""
    kanten = []
    nxt = 1
    for laenge in beine:
        vor = 0
        for _ in range(laenge):
            kanten.append((vor, nxt))
            vor = nxt
            nxt += 1
    return adj_aus_kanten(nxt, kanten)


def gabel(k, laenge, abweichend):
    """Wurzel 0 mit k Ästen; ein Ast ist ein Stamm aus a Knoten, dessen letzter Knoten sich in zwei Zinken der Längen b und c gabelt.
    Normal (L, L, L); der abweichende Ast hat (L-1, L+1, L): gleiche Knotenzahl und Gradfolge, die Gabel liegt eine Stelle höher. n = 3 L k + 1."""
    kanten = []
    nxt = 1
    for i in range(k):
        a, b, c = (laenge - 1, laenge + 1, laenge) if (abweichend and i == 0) else (laenge, laenge, laenge)
        vor = 0
        for _ in range(a):
            kanten.append((vor, nxt))
            vor = nxt
            nxt += 1
        gabelknoten = vor
        for ln in (b, c):
            vor = gabelknoten
            for _ in range(ln):
                kanten.append((vor, nxt))
                vor = nxt
                nxt += 1
    return adj_aus_kanten(nxt, kanten)


def spinne_beine_t1(k, laenge):
    """Spinne 1 des Härtefalls: zwei Beine der Länge L+1, sonst L (Nabe ist das einzige Zentrum, Höhe L+1)."""
    return [laenge + 1] * 2 + [laenge] * (k - 2)


def spinne_beine_t2(k, laenge):
    """Spinne 2 des Härtefalls: gleiche Knotenzahl, Gradfolge, Nabe und Höhe; drei Beine L+1, eines L-1, sonst L (k >= 4)."""
    return [laenge + 1] * 3 + [laenge - 1] + [laenge] * (k - 4)


def zentrum(adj, zaehler=None):
    """Zentrum durch Schälen der Blätter: ein Knoten oder zwei benachbarte. `zaehler["peel"]` zählt die Kantenzugriffe beim Schälen."""
    n = len(adj)
    grad = [len(a) for a in adj]
    entfernt = [False] * n
    schicht = [v for v in range(n) if grad[v] <= 1]
    rest = n
    while rest > 2:
        neu = []
        for v in schicht:
            entfernt[v] = True
        rest -= len(schicht)
        for v in schicht:
            for w in adj[v]:
                if not entfernt[w]:
                    if zaehler is not None:
                        zaehler["peel"] += 1
                    grad[w] -= 1
                    if grad[w] == 1:
                        neu.append(w)
        schicht = neu
    return schicht


def gradfolge(adj):
    return sorted(len(a) for a in adj)


def blaetter(adj):
    return [v for v in range(len(adj)) if len(adj[v]) == 1]
