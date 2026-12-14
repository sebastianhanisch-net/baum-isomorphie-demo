"""Isomorphie freier Bäume: Kanonform (Zentrum als Wurzel), AHU mit Schrittzählung, Rückverfolgung (Backtracking) in drei Stufen B1 bis B3,
naives Probieren aller Umbenennungen und die Zahl der Automorphismen.

Zähleinheiten (je Verfahren eine eigene, nie gleichgesetzt; Verhältnisse nur als Größenordnung, weil „Schritt“ nur per Definition gleich ist):
* AHU-Schritt = Kantenzugriff beim Schälen (`peel`) + gelesenes Kind-Etikett (`read`) + Vergleich beim Sortieren der Kind-Etiketten (`cmp`, eigene zählende
  Einfügesortierung, nicht die von CPython) + Wörterbuchzugriff (`dict`, einer je Knoten).
* Backtracking-Schritt = geprüfter FREIER Kandidat (`free`; belegte Kandidaten werden übersprungen und nicht gezählt, `scan` zählt sie nur zur Kontrolle)
  + Vorprüfung der Gradfolge (n) + Schälen (`peel`, B2 und B3) + Berechnung von Größe und Höhe (`inv`, B3: n je Wurzel).
* Permutation = ein geprüfter Kandidat der naiven Umbenennung (eigene Einheit).
Die Stufen sind fest gebaut und an keiner Instanz abgestimmt: B1 = Grad + Eltern-Konsistenz, Wurzel von T1 = Knoten 0, Wurzel von T2 beliebig; B2 = Wurzeln im
Zentrum; B3 = B2 + Filter auf Teilbaumgröße und -höhe. Reihenfolge: Breitensuche, chronologische Rückverfolgung. Tiefensuche und „engstes Feld zuerst“ sind nicht gebaut.
AHU ist hier die Fassung mit Wörterbuch und Sortieren der Kind-Etiketten je Knoten (Aho, Hopcroft, Ullman 1974; Lesestufe S, das Buch nicht gelesen), nicht die
Bucket-/Radix-Sortierung der Originalfassung."""

import itertools
import math

from bim_trees import zentrum


def neuer_zaehler():
    return {"peel": 0, "read": 0, "cmp": 0, "dict": 0}


def sortiere_zaehlend(werte, zaehler):
    """Einfügesortierung von hinten; jeder Vergleich zweier Etiketten zählt in `zaehler["cmp"]`. Eine bereits sortierte Liste der Länge m kostet m-1 Vergleiche."""
    a = list(werte)
    for i in range(1, len(a)):
        x = a[i]
        j = i - 1
        while j >= 0:
            zaehler["cmp"] += 1
            if a[j] <= x:
                break
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = x
    return a


class Register:
    """Wörterbuch Kind-Etiketten-Tupel -> Etikett (gleiche Teilbäume bekommen dasselbe Etikett)."""

    def __init__(self):
        self.d = {}

    def etikett(self, schluessel):
        v = self.d.get(schluessel)
        if v is None:
            v = len(self.d)
            self.d[schluessel] = v
        return v


def bfs_ordnung(adj, wurzel, verboten=-1):
    """Knoten in Breitensuchreihenfolge ab `wurzel` und die Eltern; der Nachbar `verboten` der Wurzel wird nicht betreten (zwei Zentren: die andere Hälfte)."""
    eltern = {wurzel: verboten}
    ordnung = [wurzel]
    for u in ordnung:
        for w in adj[u]:
            if w != eltern[u]:
                eltern[w] = u
                ordnung.append(w)
    return ordnung, eltern


# ------------------------------------------------------------------------------------------------------------------------ Kanonform (Zeichenfolge)
def wurzel_form(adj, wurzel, verboten=-1):
    """Kanonform des Wurzelbaums als Klammerfolge: '(' + aufsteigend sortierte Formen der Kinder + ')'. Ein Blatt ist '()'."""
    ordnung, eltern = bfs_ordnung(adj, wurzel, verboten)
    kinder = {u: [] for u in ordnung}
    form = {}
    for u in reversed(ordnung):
        form[u] = "(" + "".join(sorted(kinder[u])) + ")"
        if u != wurzel:
            kinder[eltern[u]].append(form[u])
    return form[wurzel]


def kanonform(adj):
    """Kanonform des freien Baums: Wurzel im Zentrum; bei zwei Zentren beide Hälften, aufsteigend sortiert und mit '|' getrennt."""
    c = zentrum(adj)
    if len(c) == 1:
        return wurzel_form(adj, c[0])
    return "|".join(sorted((wurzel_form(adj, c[0], c[1]), wurzel_form(adj, c[1], c[0]))))


# ------------------------------------------------------------------------------------------------------------------------------------------ AHU
def wurzel_etikett(adj, wurzel, verboten, reg, zaehler):
    """AHU für einen Wurzelbaum: Etikett der Wurzel; Kind-Etiketten werden gelesen, sortiert und im Wörterbuch nachgeschlagen."""
    ordnung, eltern = bfs_ordnung(adj, wurzel, verboten)
    kinder = {u: [] for u in ordnung}
    etikett = {}
    for u in reversed(ordnung):
        ks = sortiere_zaehlend(kinder[u], zaehler)
        zaehler["read"] += len(ks)
        zaehler["dict"] += 1
        etikett[u] = reg.etikett(tuple(ks))
        if u != wurzel:
            kinder[eltern[u]].append(etikett[u])
    return etikett[wurzel]


def ahu_schluessel(adj, reg, zaehler):
    """Schlüssel des freien Baums: Zahl der Zentren und die (sortierten) Etiketten der Wurzeln im Zentrum."""
    c = zentrum(adj, zaehler)
    wurzeln = [(c[0], -1)] if len(c) == 1 else [(c[0], c[1]), (c[1], c[0])]
    et = [wurzel_etikett(adj, w, v, reg, zaehler) for w, v in wurzeln]
    return (len(c),) + tuple(sorted(et))


def ahu_paar(adj1, adj2):
    """(isomorph?, AHU-Schritte beider Bäume zusammen, Zähler je Art). Beide Bäume teilen ein Wörterbuch."""
    zaehler = neuer_zaehler()
    reg = Register()
    k1 = ahu_schluessel(adj1, reg, zaehler)
    k2 = ahu_schluessel(adj2, reg, zaehler)
    return k1 == k2, sum(zaehler.values()), zaehler


# ----------------------------------------------------------------------------------------------------------------------------------- Automorphismen
def _wurzel_aut(adj, wurzel, verboten, reg):
    ordnung, eltern = bfs_ordnung(adj, wurzel, verboten)
    kinder = {u: [] for u in ordnung}
    etikett = {}
    aut = 1
    for u in reversed(ordnung):
        ks = sorted(kinder[u])
        for _, gruppe in itertools.groupby(ks):
            aut *= math.factorial(len(list(gruppe)))
        etikett[u] = reg.etikett(tuple(ks))
        if u != wurzel:
            kinder[eltern[u]].append(etikett[u])
    return etikett[wurzel], aut


def automorphismen(adj):
    """|Aut| des freien Baums: Produkt über alle Knoten der Fakultäten der Vielfachheiten gleicher Kind-Teilbäume (bei zwei Zentren mal 2, wenn die Hälften gleich sind)."""
    c = zentrum(adj)
    reg = Register()
    if len(c) == 1:
        return _wurzel_aut(adj, c[0], -1, reg)[1]
    la, aa = _wurzel_aut(adj, c[0], c[1], reg)
    lb, ab = _wurzel_aut(adj, c[1], c[0], reg)
    return aa * ab * (2 if la == lb else 1)


def hat_symmetrie(adj):
    """Gibt es einen nichttrivialen Automorphismus? Genau dann, wenn irgendwo zwei gleiche Kind-Teilbäume hängen oder (zwei Zentren) die Hälften gleich sind."""
    c = zentrum(adj)
    reg = Register()
    wurzeln = [(c[0], -1)] if len(c) == 1 else [(c[0], c[1]), (c[1], c[0])]
    et = []
    for w, v in wurzeln:
        ordnung, eltern = bfs_ordnung(adj, w, v)
        kinder = {u: [] for u in ordnung}
        etikett = {}
        for u in reversed(ordnung):
            ks = sorted(kinder[u])
            for i in range(len(ks) - 1):
                if ks[i] == ks[i + 1]:
                    return True
            etikett[u] = reg.etikett(tuple(ks))
            if u != w:
                kinder[eltern[u]].append(etikett[u])
        et.append(etikett[w])
    return len(et) == 2 and et[0] == et[1]


# --------------------------------------------------------------------------------------------------------------------------------- Backtracking
def groesse_hoehe(adj, ordnung, eltern):
    """Teilbaumgröße und -höhe (in Kanten) aller Knoten für die Wurzel `ordnung[0]`."""
    n = len(adj)
    groesse = [1] * n
    hoehe = [0] * n
    for u in reversed(ordnung):
        p = eltern[u]
        if p >= 0:
            groesse[p] += groesse[u]
            if hoehe[u] + 1 > hoehe[p]:
                hoehe[p] = hoehe[u] + 1
    return groesse, hoehe


def _suche(adj2, ordnung, eltern, wurzelkandidaten, passt, zaehler, grenze, k_wurzel):
    """Rückverfolgung in der Reihenfolge `ordnung` (Breitensuche von T1): Knoten i bekommt einen freien Nachbarn des Bildes seines Elternknotens, der `passt`.
    Rückgabe True (Zuordnung gefunden), False (erschöpft) oder None (Grenze erreicht). `zaehler["ebene1"]` zählt, wie oft die Wurzel samt allen ihren Kindern
    zugeordnet war (k_wurzel = Zahl der Kinder der Wurzel)."""
    n = len(ordnung)
    bild = {}
    belegt = [False] * len(adj2)
    iteratoren = [None] * n
    iteratoren[0] = iter(wurzelkandidaten)
    i = 0
    while True:
        u = ordnung[i]
        gefunden = False
        for c in iteratoren[i]:
            zaehler["scan"] += 1
            if belegt[c]:
                continue
            zaehler["free"] += 1
            if zaehler["free"] > grenze:
                return None
            if not passt(u, c):
                continue
            bild[u] = c
            belegt[c] = True
            gefunden = True
            break
        if gefunden:
            if i == n - 1:
                return True
            i += 1
            if i == k_wurzel + 1:
                zaehler["ebene1"] += 1
            iteratoren[i] = iter(adj2[bild[eltern[ordnung[i]]]])
        else:
            if i == 0:
                return False
            i -= 1
            u = ordnung[i]
            belegt[bild[u]] = False
            del bild[u]


STUFEN = ("B1", "B2", "B3")


def bt_paar(adj1, adj2, stufe, grenze):
    """Isomorphie durch Rückverfolgung. Rückgabe (True/False/None, Schritte, Zähler); None = Grenze `grenze` freier Kandidaten erreicht (Schritte sind dann eine Untergrenze).
    Schritte = n (Vorprüfung der Gradfolge) + Schälen + Größe/Höhe + geprüfte freie Kandidaten; Zeit wird nicht gemessen."""
    if stufe not in STUFEN:
        raise ValueError(f"unbekannte Stufe {stufe}")
    n = len(adj1)
    z = {"pre": n, "peel": 0, "inv": 0, "free": 0, "scan": 0, "ebene1": 0}
    if n != len(adj2):
        return False, 0, z
    d1 = [len(a) for a in adj1]
    d2 = [len(a) for a in adj2]
    if sorted(d1) != sorted(d2):
        return False, z["pre"], z
    if stufe == "B1":
        ordnung, eltern = bfs_ordnung(adj1, 0)
        r = _suche(adj2, ordnung, eltern, range(n), lambda u, c: d2[c] == d1[u], z, grenze, len(adj1[0]))
    else:
        c1 = zentrum(adj1, z)
        c2 = zentrum(adj2, z)
        if len(c1) != len(c2):
            return False, z["pre"] + z["peel"], z
        ordnung, eltern = bfs_ordnung(adj1, c1[0])
        if stufe == "B2":
            r = _suche(adj2, ordnung, eltern, c2, lambda u, c: d2[c] == d1[u], z, grenze, len(adj1[c1[0]]))
        else:
            s1, h1 = groesse_hoehe(adj1, ordnung, eltern)
            z["inv"] += n
            r = False
            for r2 in c2:
                o2, p2 = bfs_ordnung(adj2, r2)
                s2, h2 = groesse_hoehe(adj2, o2, p2)
                z["inv"] += n
                r = _suche(adj2, ordnung, eltern, [r2], lambda u, c: d2[c] == d1[u] and s2[c] == s1[u] and h2[c] == h1[u], z, grenze, len(adj1[c1[0]]))
                if r is not False:
                    break
    schritte = z["pre"] + z["peel"] + z["inv"] + z["free"]
    return r, schritte, z


# ----------------------------------------------------------------------------------------------------------------------------- naives Permutieren
def permutieren(adj1, adj2, n_max=9):
    """Strohmann: alle Umbenennungen in lexikografischer Reihenfolge probieren. Rückgabe (isomorph?, Zahl der geprüften Permutationen); n! wächst: n <= n_max."""
    n = len(adj1)
    if n != len(adj2):
        return False, 0
    if n > n_max:
        raise ValueError(f"naives Permutieren nur bis n = {n_max}")
    kanten2 = {u * n + w for u in range(n) for w in adj2[u]}
    kanten1 = [(u, w) for u in range(n) for w in adj1[u] if u < w]
    versuche = 0
    for perm in itertools.permutations(range(n)):
        versuche += 1
        if all(perm[u] * n + perm[w] in kanten2 for u, w in kanten1):
            return True, versuche
    return False, versuche
