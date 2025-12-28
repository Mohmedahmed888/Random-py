import heapq
import math
from itertools import combinations
from collections import deque

class GraphAlgorithms:
    def __init__(self, graph, visualizer=None):
        self.graph = graph
        self.visualizer = visualizer
    
    def bfs(self, start_node):
        visited = set()
        queue = deque([start_node])
        parents = {start_node: None}
        
        while queue:
            node = queue.popleft()
            if node not in visited:
                self._highlight_node(node, 'current')
                visited.add(node)
                
                for neighbor in sorted(self.graph.graph.get(node, [])):
                    if neighbor not in visited:
                        parents[neighbor] = node
                        self._highlight_edge(node, neighbor)
                        queue.append(neighbor)
                
                self._highlight_node(node, 'visited')
        
        self._show_path_info(visited, parents)
    
    def dfs(self, start_node):
        visited = set()
        stack = [start_node]
        parents = {start_node: None}
        
        while stack:
            node = stack.pop()
            if node not in visited:
                self._highlight_node(node, 'current')
                visited.add(node)
                
                for neighbor in sorted(self.graph.graph.get(node, []), reverse=True):
                    if neighbor not in visited:
                        parents[neighbor] = node
                        self._highlight_edge(node, neighbor)
                        stack.append(neighbor)
                
                self._highlight_node(node, 'visited')
        
        self._show_path_info(visited, parents)
    
    def dijkstra(self, start_node):
        nodes = self.graph.get_nodes()
        distances = {node: float('inf') for node in nodes}
        distances[start_node] = 0
        predecessors = {node: None for node in nodes}
        unvisited = set(nodes)
        
        while unvisited:
            current = min(unvisited, key=lambda node: distances[node])
            unvisited.remove(current)
            
            self._highlight_node(current, 'current')
            
            for neighbor in self.graph.graph.get(current, []):
                edge_weight = self.graph.weights.get((current, neighbor), 1)
                new_dist = distances[current] + edge_weight
                
                if new_dist < distances[neighbor]:
                    distances[neighbor] = new_dist
                    predecessors[neighbor] = current
                    self._highlight_edge(current, neighbor, 'path')
            
            self._highlight_node(current, 'visited')
        
        self._show_shortest_paths(start_node, distances, predecessors)
    
    def astar(self, start_node, goal_node, heuristic):
        open_set = []
        heapq.heappush(open_set, (0, start_node))
        came_from = {}
        g_score = {node: float('inf') for node in self.graph.get_nodes()}
        g_score[start_node] = 0
        f_score = {node: float('inf') for node in self.graph.get_nodes()}
        f_score[start_node] = heuristic(start_node, goal_node)
        
        while open_set:
            current = heapq.heappop(open_set)[1]
            
            self._highlight_node(current, 'current')
            
            if current == goal_node:
                path = self._reconstruct_path(came_from, current)
                self._visualize_path(path)
                return path
                
            for neighbor in self.graph.graph.get(current, []):
                tentative_g_score = g_score[current] + self.graph.weights.get((current, neighbor), 1)
                
                if tentative_g_score < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g_score
                    f_score[neighbor] = g_score[neighbor] + heuristic(neighbor, goal_node)
                    
                    if neighbor not in [i[1] for i in open_set]:
                        heapq.heappush(open_set, (f_score[neighbor], neighbor))
                    
                    self._highlight_edge(current, neighbor, 'path')
            
            self._highlight_node(current, 'visited')
        
        self.visualizer.result_text.insert("end", "No path found!\n")
        return None
    
    def kruskal(self):
        edges = []
        for u, v, weight in self.graph.get_edges():
            edges.append((weight, u, v))
        edges.sort()
        
        parent = {node: node for node in self.graph.get_nodes()}
        
        def find(node):
            while parent[node] != node:
                node = parent[node]
            return node
        
        result = []
        total_weight = 0
        
        for weight, u, v in edges:
            root_u = find(u)
            root_v = find(v)
            
            if root_u != root_v:
                result.append((u, v, weight))
                parent[root_v] = root_u
                total_weight += weight
                
                self._highlight_edge(u, v, 'path')
                self._highlight_node(u, 'current')
                self._highlight_node(v, 'current')
                self.visualizer.result_text.insert("end", f"Added edge: {u}-{v} (weight: {weight})\n")
                
                self._highlight_node(u, 'node')
                self._highlight_node(v, 'node')
        
        self.visualizer.result_text.insert("end", f"\nTotal MST weight: {total_weight}\n")
        return result
    
    def floyd_warshall(self):
        nodes = self.graph.get_nodes()
        n = len(nodes)
        node_index = {node: i for i, node in enumerate(nodes)}
        
        dist = [[float('inf')] * n for _ in range(n)]
        next_node = [[None] * n for _ in range(n)]
        
        for i in range(n):
            dist[i][i] = 0
        
        for u, v, weight in self.graph.get_edges():
            dist[node_index[u]][node_index[v]] = weight
            next_node[node_index[u]][node_index[v]] = v
        
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    if dist[i][k] + dist[k][j] < dist[i][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]
                        next_node[i][j] = next_node[i][k]
            
            self.visualizer.result_text.insert("end", f"Processing intermediate node {nodes[k]} ({k+1}/{n})\n")
        
        self.visualizer.result_text.insert("end", "\nAll-pairs shortest paths:\n")
        for i, j in combinations(range(n), 2):
            u, v = nodes[i], nodes[j]
            if dist[i][j] != float('inf'):
                path = self._reconstruct_floyd_path(u, v, next_node, node_index)
                self.visualizer.result_text.insert("end", f"{u} -> {v}: {path} (distance: {dist[i][j]})\n")
            else:
                self.visualizer.result_text.insert("end", f"{u} -> {v}: No path\n")
        
        return dist
    
    def _highlight_node(self, node, color_type):
        if self.visualizer:
            self.visualizer.canvas.itemconfig(f"node_{node}", 
                                           fill=self.visualizer.colors[color_type])
            self.visualizer.update()
            self.visualizer.after(self.visualizer.speed_scale.get())
    
    def _highlight_edge(self, u, v, color_type='edge'):
        if self.visualizer:
            self.visualizer.canvas.itemconfig(f"edge_{u}_{v}", 
                                           fill=self.visualizer.colors[color_type])
            self.visualizer.update()
            self.visualizer.after(self.visualizer.speed_scale.get())
    
    def _show_path_info(self, visited, parents):
        if self.visualizer:
            self.visualizer.result_text.insert("end", "\nPath information:\n")
            for node in visited:
                path = []
                current = node
                while current is not None:
                    path.append(current)
                    current = parents[current]
                path_str = " <- ".join(reversed(path))
                self.visualizer.result_text.insert("end", f"To {node}: {path_str}\n")
    
    def _show_shortest_paths(self, start_node, distances, predecessors):
        if self.visualizer:
            self.visualizer.result_text.insert("end", "\nShortest paths:\n")
            for node in sorted(distances.keys()):
                if node != start_node:
                    path = self._reconstruct_path(predecessors, node)
                    self.visualizer.result_text.insert("end", 
                        f"To {node}: {' -> '.join(path)} (distance: {distances[node]})\n")
    
    def _reconstruct_path(self, came_from, current):
        path = [current]
        while current in came_from:
            current = came_from[current]
            path.append(current)
        path.reverse()
        return path
    
    def _reconstruct_floyd_path(self, u, v, next_node, node_index):
        if next_node[node_index[u]][node_index[v]] is None:
            return []
        path = [u]
        while u != v:
            u = next_node[node_index[u]][node_index[v]]
            path.append(u)
        return " -> ".join(path)
    
    def _visualize_path(self, path):
        for i in range(len(path)-1):
            self._highlight_node(path[i], 'path')
            self._highlight_edge(path[i], path[i+1], 'path')
        if path:
            self._highlight_node(path[-1], 'path')