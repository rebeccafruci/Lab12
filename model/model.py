import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self.G=nx.Graph()
        self._id_map={}
        self._best_path=[]
        self._best_cost=float("inf")

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        self.G.clear()

        # 1. Recupera tutti i magazzini dal DAO
        self._id_map = DAO.get_all_magazzini()
        if not self._id_map:
            return

        # 2. Recupera le rotte fino all'anno selezionato
        rotte = DAO.get_rotte_fino_ad_anno(year)
        if not rotte:
            return

        fattori = {
            "autostrada": 1.0,
            "statale": 1.5,
            "sterrata": 2.0
        }

        # 3. Aggiunge gli archi pesati (NetworkX aggiunge automaticamente solo i magazzini coinvolti)
        for id_m1, id_m2, distanza, tipo_strada in rotte:
            m1 = self._id_map.get(id_m1)
            m2 = self._id_map.get(id_m2)
            if m1 is not None and m2 is not None and m1 != m2:
                fattore = fattori.get(tipo_strada.strip().lower(), 1.0)
                peso = distanza * fattore
                self.G.add_edge(m1, m2, weight=peso)

    def get_num_nodes(self):
        return self.G.number_of_nodes()

    def get_num_edges(self):
        return self.G.number_of_edges()

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        if self.G.number_of_edges() == 0:
            return 0, 0
        pesi = [data["weight"] for _, _, data in self.G.edges(data=True)]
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
        for _, _, data in self.G.edges(data=True):
            w = data["weight"]
            if w < soglia:
                minori += 1
            elif w > soglia:
                maggiori += 1
        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""

    def get_shortest_path(self, soglia: float):
        """
        Esegue e confronta entrambe le tecniche richieste dalla traccia:
        1) Ricerca ricorsiva (backtracking con pruning)
        2) Supporto metodi NetworkX (sottografo filtrato + Dijkstra)
        Restituisce la lista ordinata di Magazzini del cammino minimo trovato
        (oppure [] se non esiste alcun cammino valido).
        """
        percorso_ricorsivo, costo_ricorsivo = self.get_shortest_path_recursive(soglia)
        percorso_nx, costo_nx = self.get_shortest_path_networkx(soglia)

        return percorso_ricorsivo

    #TECNICA 1: Algoritmo Ricorsivo
    def get_shortest_path_recursive(self, soglia: float):
        self._best_path = []
        self._best_cost = float("inf")

        # Costruiamo il sottografo con gli archi aventi peso > soglia
        subgraph = nx.Graph()
        for u, v, data in self.G.edges(data=True):
            if data["weight"] > soglia:
                subgraph.add_edge(u, v, weight=data["weight"])

        for start_node in subgraph.nodes():
            self._ricorsione(subgraph, [start_node], {start_node}, 0.0)

        if not self._best_path:
            return [], 0.0
        return self._best_path, self._best_cost

    def _ricorsione(self, graph: nx.Graph, parziale: list, visitati: set, costo_corrente: float):
        # Pruning: se il costo parziale supera già il miglior costo trovato, interrompiamo il ramo
        if costo_corrente >= self._best_cost:
            return

        # Vincolo: almeno 2 archi -> almeno 3 nodi nel cammino
        if len(parziale) >= 3:
            self._best_cost = costo_corrente
            self._best_path = list(parziale)

        ultimo = parziale[-1]
        for vicino in graph.neighbors(ultimo):
            if vicino not in visitati:
                peso_arco = graph[ultimo][vicino]["weight"]
                if costo_corrente + peso_arco < self._best_cost:
                    visitati.add(vicino)
                    parziale.append(vicino)
                    self._ricorsione(graph, parziale, visitati, costo_corrente + peso_arco)
                    parziale.pop()
                    visitati.remove(vicino)

    #TECNICA 2: Supporto Metodi NetworkX
    def get_shortest_path_networkx(self, soglia: float):
        """
        Utilizza un sottografo filtrato sui soli archi con peso > soglia e sfrutta
        i cammini minimi di NetworkX cercando la coppia di nodi a distanza minima
        che richieda almeno 2 archi (3 nodi).
        """
        subgraph = nx.Graph()
        for u, v, data in self.G.edges(data=True):
            if data["weight"] > soglia:
                subgraph.add_edge(u, v, weight=data["weight"])

        best_path = []
        best_cost = float("inf")

        # Per ogni nodo, calcoliamo i cammini minimi pesati verso tutti gli altri nodi
        for source in subgraph.nodes():
            lengths, paths = nx.single_source_dijkstra(subgraph, source, weight="weight")
            for target, path in paths.items():
                if len(path) >= 3 and lengths[target] < best_cost:
                    best_cost = lengths[target]
                    best_path = path

        if not best_path:
            return [], 0.0
        return best_path, best_cost
