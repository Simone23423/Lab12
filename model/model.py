import networkx as nx
from database.dao import DAO
class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self.G = nx.Graph()

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        self.G.clear()

        fattori = {
            "autostrada": 1,
            "statale": 1.5,
            "sterrata": 2
        }

        rotte = DAO.get_rotte(year)

        for m1, m2, distanza, tipo in rotte:
            peso = round(distanza * fattori[tipo], 3)

            self.G.add_edge(m1, m2, weight=peso)

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        pesi = [
            dati["weight"]
            for _, _, dati in self.G.edges(data=True)
        ]

        if not pesi:
            return None, None

        return min(pesi), max(pesi)

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        minori = 0
        maggiori = 0

        for _, _, dati in self.G.edges(data=True):
            peso = dati["weight"]

            if peso < soglia:
                minori += 1
            elif peso > soglia:
                maggiori += 1

        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""

    def get_path_weight(self, cammino):
        return round(sum(
            self.G[a][b]["weight"]
            for a, b in zip(cammino, cammino[1:])
        ), 3)

    def cammino_minimo_networkx(self, soglia):
        grafo = nx.Graph()

        for a, b, dati in self.G.edges(data=True):
            if dati["weight"] > soglia:
                grafo.add_edge(a, b, weight=dati["weight"])

        migliore = []
        peso_minimo = float("inf")

        for partenza in grafo.nodes():
            destinazioni = set(grafo.nodes()) - {partenza}

            for cammino in nx.all_simple_paths(
                    grafo, partenza, destinazioni, cutoff=2):

                if len(cammino) == 3:
                    peso = self.get_path_weight(cammino)

                    if peso < peso_minimo:
                        migliore = cammino
                        peso_minimo = peso

        return migliore

    def cammino_minimo_ricorsivo(self, soglia):
        migliore = []
        peso_minimo = float("inf")

        def ricorsione(cammino, peso):
            nonlocal migliore, peso_minimo

            if peso >= peso_minimo:
                return

            if len(cammino) == 3:
                migliore = cammino.copy()
                peso_minimo = peso
                return

            ultimo = cammino[-1]

            for vicino in self.G.neighbors(ultimo):
                peso_arco = self.G[ultimo][vicino]["weight"]

                if vicino not in cammino and peso_arco > soglia:
                    cammino.append(vicino)

                    ricorsione(
                        cammino,
                        round(peso + peso_arco, 3)
                    )

                    cammino.pop()

        for partenza in self.G.nodes():
            ricorsione([partenza], 0)

        return migliore

    def get_cammino_minimo(self, soglia):
        a = self.cammino_minimo_networkx(soglia)
        b = self.cammino_minimo_ricorsivo(soglia)

        assert bool(a) == bool(b)
        assert self.get_path_weight(a) == self.get_path_weight(b)

        return a
