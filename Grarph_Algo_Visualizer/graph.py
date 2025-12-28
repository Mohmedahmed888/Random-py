from collections import deque, defaultdict

class Graph:
    def __init__(self, visualizer=None):
        self.graph = defaultdict(list)
        self.weights = {}
        self.visualizer = visualizer
    
    def add_node(self, node):
        if node not in self.graph:
            self.graph[node] = []
    
    def add_edge(self, u, v, weight=1):
        self.graph[u].append(v)
        self.weights[(u, v)] = weight
    
    def get_nodes(self):
        return list(self.graph.keys())
    
    def get_edges(self):
        edges = []
        for u in self.graph:
            for v in self.graph[u]:
                edges.append((u, v, self.weights.get((u, v), 1)))
        return edges
    
    def to_dict(self):
        graph_dict = {}
        for u in self.graph:
            graph_dict[u] = []
            for v in self.graph[u]:
                weight = self.weights.get((u, v), 1)
                if weight != 1:
                    graph_dict[u].append([v, weight])
                else:
                    graph_dict[u].append(v)
        return graph_dict
    
    def from_dict(self, graph_dict):
        self.graph = defaultdict(list)
        self.weights = {}
        for u in graph_dict:
            for v in graph_dict[u]:
                if isinstance(v, list):
                    self.add_edge(u, v[0], v[1])
                else:
                    self.add_edge(u, v)