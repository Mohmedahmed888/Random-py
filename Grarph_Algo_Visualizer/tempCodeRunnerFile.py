import customtkinter as ctk
from tkinter.colorchooser import askcolor
import tkinter as tk
import json
import math
from collections import deque

class Graph:
    def __init__(self):
        self.graph = {}
        self.weights = {}

    def add_edge(self, u, v, weight=1):
        if u not in self.graph:
            self.graph[u] = []
        self.graph[u].append(v)
        self.weights[(u, v)] = weight

    def animate_traversal(self, algorithm, start_node, canvas, node_positions, result_text, colors):
        visited = set()
        queue_stack = deque([start_node])
        parents = {start_node: None}
        distances = {start_node: 0}
        
        while queue_stack:
            if algorithm == "bfs":
                v = queue_stack.popleft()
            else:  # dfs
                v = queue_stack.pop()
                
            if v not in visited:
                visited.add(v)
                x, y = node_positions[v]

                # Highlight current node
                canvas.itemconfig(f"node_{v}", fill=colors['current'])
                result_text.insert(ctk.END, f"{v} ")
                self.master.update()
                canvas.after(self.speed_scale.get())

                # Explore neighbors
                for neighbour in sorted(self.graph.get(v, [])):
                    if neighbour not in visited:
                        parents[neighbour] = v
                        distances[neighbour] = distances[v] + self.weights.get((v, neighbour), 1)
                        
                        # Animate edge exploration
                        self.animate_edge(canvas, v, neighbour, colors)
                        queue_stack.append(neighbour)
                        
                # Mark node as visited
                canvas.itemconfig(f"node_{v}", fill=colors['visited'])
                
        # Show path information
        self.display_path_info(distances, parents)

    def animate_edge(self, canvas, u, v, colors):
        x1, y1 = self.node_positions[u]
        x2, y2 = self.node_positions[v]
        
        # Calculate arrow parameters
        dx, dy = x2 - x1, y2 - y1
        angle = math.atan2(dy, dx)
        arrow_length = math.sqrt(dx**2 + dy**2)
        head_length = 15
        adjusted_length = arrow_length - 15
        
        # Draw animated edge
        edge_id = canvas.create_line(
            x1, y1, 
            x1 + adjusted_length * math.cos(angle), 
            y1 + adjusted_length * math.sin(angle),
            fill=colors['edge'],
            arrow=tk.LAST,
            width=2
        )
        
        # Animate weight display
        weight = self.weights.get((u, v), 1)
        weight_text = canvas.create_text(
            (x1 + x2) / 2, (y1 + y2) / 2,
            text=str(weight),
            fill=colors['weight'],
            font=('Arial', 10, 'bold')
        )
        
        self.master.update()
        canvas.after(self.speed_scale.get())
        return edge_id, weight_text

class GraphVisualizer(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Window setup
        self.title("Graph Traversal Visualizer")
        self.geometry("1200x800")
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")
        
        # Graph data
        self.graph = Graph()
        self.node_positions = {}
        self.node_radius = 20
        self.dragged_node = None
        
        # UI colors
        self.colors = {
            'node': '#E1E1E1',
            'edge': '#555555',
            'current': '#FF6B6B',
            'visited': '#4ECDC4',
            'weight': '#333333',
            'path': '#FFA500'
        }
        
        # Create UI
        self.create_widgets()
        
        # Default graph
        self.load_sample_graph()

    def create_widgets(self):
        # Control frame
        control_frame = ctk.CTkFrame(self)
        control_frame.pack(side=ctk.LEFT, fill=ctk.Y, padx=10, pady=10)
        
        # Graph input
        ctk.CTkLabel(control_frame, text="Graph Input:").pack(pady=(10, 0))
        self.graph_input = ctk.CTkTextbox(control_frame, width=250, height=150)
        self.graph_input.pack()
        
        # Algorithm selection
        ctk.CTkLabel(control_frame, text="Algorithm:").pack(pady=(10, 0))
        self.algorithm_var = ctk.StringVar(value="bfs")
        ctk.CTkRadioButton(control_frame, text="BFS", variable=self.algorithm_var, value="bfs").pack(anchor=ctk.W)
        ctk.CTkRadioButton(control_frame, text="DFS", variable=self.algorithm_var, value="dfs").pack(anchor=ctk.W)
        ctk.CTkRadioButton(control_frame, text="Dijkstra", variable=self.algorithm_var, value="dijkstra").pack(anchor=ctk.W)
        
        # Start node
        ctk.CTkLabel(control_frame, text="Start Node:").pack(pady=(10, 0))
        self.start_node_entry = ctk.CTkEntry(control_frame)
        self.start_node_entry.pack()
        
        # Speed control
        ctk.CTkLabel(control_frame, text="Animation Speed:").pack(pady=(10, 0))
        self.speed_scale = ctk.CTkSlider(control_frame, from_=50, to=1000, orientation=ctk.HORIZONTAL)
        self.speed_scale.set(300)
        self.speed_scale.pack()
        
        # Buttons
        ctk.CTkButton(control_frame, text="Load Graph", command=self.load_graph).pack(pady=10)
        ctk.CTkButton(control_frame, text="Run Algorithm", command=self.run_algorithm).pack(pady=5)
        ctk.CTkButton(control_frame, text="Clear Canvas", command=self.clear_canvas).pack(pady=5)
        ctk.CTkButton(control_frame, text="Save Graph", command=self.save_graph).pack(pady=5)
        
        # Result display
        ctk.CTkLabel(control_frame, text="Traversal Result:").pack(pady=(10, 0))
        self.result_text = ctk.CTkTextbox(control_frame, width=250, height=100)
        self.result_text.pack()
        
        # Canvas for graph drawing
        self.canvas_frame = ctk.CTkFrame(self)
        self.canvas_frame.pack(side=ctk.RIGHT, fill=ctk.BOTH, expand=True, padx=10, pady=10)
        
        self.canvas = tk.Canvas(self.canvas_frame, bg="white", bd=2, relief=ctk.SUNKEN)
        self.canvas.pack(fill=ctk.BOTH, expand=True)
        
        # Canvas bindings for interactive editing
        self.canvas.bind("<Button-1>", self.handle_click)
        self.canvas.bind("<B1-Motion>", self.handle_drag)
        self.canvas.bind("<ButtonRelease-1>", self.handle_release)
        self.canvas.bind("<Button-3>", self.start_edge)
        self.canvas.bind("<ButtonRelease-3>", self.end_edge)

    def load_sample_graph(self):
        sample_graph = {
            "A": ["B", "C"],
            "B": ["D", "E"],
            "C": ["F", "G"],
            "D": ["H"],
            "E": ["I"],
            "F": ["J"],
            "G": [],
            "H": [],
            "I": [],
            "J": []
        }
        self.graph_input.insert("1.0", json.dumps(sample_graph, indent=2))
        self.start_node_entry.insert(0, "A")
        
        # Position nodes in a tree layout
        level_height = 100
        level_spacing = 150
        
        positions = {
            "A": (400, 50),
            "B": (300, 150),
            "C": (500, 150),
            "D": (250, 250),
            "E": (350, 250),
            "F": (450, 250),
            "G": (550, 250),
            "H": (225, 350),
            "I": (325, 350),
            "J": (425, 350)
        }
        
        self.node_positions = positions
        self.draw_graph()

    def draw_graph(self):
        self.canvas.delete("all")
        
        # Draw edges
        for u in self.graph.graph:
            for v in self.graph.graph[u]:
                self.draw_edge(u, v)
        
        # Draw nodes
        for node in self.node_positions:
            self.draw_node(node)
    
    def draw_node(self, node):
        x, y = self.node_positions[node]
        self.canvas.create_oval(
            x - self.node_radius, y - self.node_radius,
            x + self.node_radius, y + self.node_radius,
            fill=self.colors['node'], outline="black", tags=f"node_{node}"
        )
        self.canvas.create_text(
            x, y, text=node, fill="black", font=('Arial', 12, 'bold'), tags=f"label_{node}"
        )
    
    def draw_edge(self, u, v):
        x1, y1 = self.node_positions[u]
        x2, y2 = self.node_positions[v]
        
        # Calculate direction vector
        dx, dy = x2 - x1, y2 - y1
        dist = math.sqrt(dx**2 + dy**2)
        dx, dy = dx/dist, dy/dist
        
        # Adjust start and end points to node boundaries
        start_x = x1 + dx * self.node_radius
        start_y = y1 + dy * self.node_radius
        end_x = x2 - dx * self.node_radius
        end_y = y2 - dy * self.node_radius
        
        # Draw edge with arrow
        self.canvas.create_line(
            start_x, start_y, end_x, end_y,
            fill=self.colors['edge'], width=2, arrow=tk.LAST, tags=f"edge_{u}_{v}"
        )
        
        # Draw weight if available
        weight = self.graph.weights.get((u, v), 1)
        if weight != 1:
            self.canvas.create_text(
                (start_x + end_x)/2, (start_y + end_y)/2,
                text=str(weight), fill=self.colors['weight'],
                font=('Arial', 10, 'bold'), tags=f"weight_{u}_{v}"
            )

    def handle_click(self, event):
        # Find if clicked on existing node
        for node, (x, y) in self.node_positions.items():
            if (x - event.x)**2 + (y - event.y)**2 <= self.node_radius**2:
                self.dragged_node = node
                return
        
        # Create new node
        node_id = self.get_new_node_id()
        self.node_positions[node_id] = (event.x, event.y)
        self.graph.graph[node_id] = []
        self.draw_node(node_id)

    def handle_drag(self, event):
        if self.dragged_node:
            self.node_positions[self.dragged_node] = (event.x, event.y)
            self.draw_graph()

    def handle_release(self, event):
        self.dragged_node = None

    def start_edge(self, event):
        # Find source node
        for node, (x, y) in self.node_positions.items():
            if (x - event.x)**2 + (y - event.y)**2 <= self.node_radius**2:
                self.edge_start = node
                return

    def end_edge(self, event):
        if hasattr(self, 'edge_start'):
            # Find target node
            for node, (x, y) in self.node_positions.items():
                if (x - event.x)**2 + (y - event.y)**2 <= self.node_radius**2:
                    if node != self.edge_start:
                        # Add edge
                        if node not in self.graph.graph[self.edge_start]:
                            self.graph.graph[self.edge_start].append(node)
                            self.graph.weights[(self.edge_start, node)] = 1  # Default weight
                            self.draw_graph()
                    break
            del self.edge_start

    def get_new_node_id(self):
        # Generate sequential node IDs (A, B, ..., Z, AA, AB, ...)
        node_count = len(self.node_positions)
        if node_count < 26:
            return chr(65 + node_count)
        else:
            return chr(64 + node_count//26) + chr(65 + node_count%26)

    def load_graph(self):
        try:
            graph_data = json.loads(self.graph_input.get("1.0", ctk.END))
            self.graph = Graph()
            
            # Clear current positions
            self.node_positions = {}
            
            # Add nodes and edges
            for u, neighbors in graph_data.items():
                for v in neighbors:
                    if isinstance(v, list):  # With weight
                        self.graph.add_edge(u, v[0], v[1])
                    else:  # Without weight
                        self.graph.add_edge(u, v)
            
            # Auto-layout nodes
            self.auto_layout_nodes()
            self.draw_graph()
            
        except Exception as e:
            self.result_text.delete("1.0", ctk.END)
            self.result_text.insert(ctk.END, f"Error loading graph: {str(e)}")

    def auto_layout_nodes(self):
        # Simple tree layout for now
        level_height = 100
        level_spacing = 150
        
        # BFS to assign levels
        levels = {}
        queue = deque()
        
        start_node = next(iter(self.graph.graph.keys()), None)  # Get first node
        queue.append((start_node, 0))
        
        while queue:
            node, level = queue.popleft()
            if node not in levels:
                levels[node] = level
                for neighbor in self.graph.graph.get(node, []):
                    queue.append((neighbor, level + 1))
        
        # Position nodes
        max_level = max(levels.values()) if levels else 0
        for level in range(max_level + 1):
            level_nodes = [n for n, l in levels.items() if l == level]
            x_spacing = 800 / (len(level_nodes) + 1)
            
            for i, node in enumerate(level_nodes):
                x = x_spacing * (i + 1)
                y = 50 + level * level_height
                self.node_positions[node] = (x, y)

    def save_graph(self):
        graph_data = {}
        for u in self.graph.graph:
            graph_data[u] = []
            for v in self.graph.graph[u]:
                weight = self.graph.weights.get((u, v), 1)
                if weight != 1:
                    graph_data[u].append([v, weight])
                else:
                    graph_data[u].append(v)
        
        self.graph_input.delete("1.0", ctk.END)
        self.graph_input.insert("1.0", json.dumps(graph_data, indent=2))

    def run_algorithm(self):
        self.result_text.delete("1.0", ctk.END)
        start_node = self.start_node_entry.get()
        
        if start_node not in self.node_positions:
            self.result_text.insert(ctk.END, f"Start node '{start_node}' not found!")
            return
        
        algorithm = self.algorithm_var.get()
        self.result_text.insert(ctk.END, f"Running {algorithm.upper()} from node {start_node}:\n")
        
        # Reset node colors
        for node in self.node_positions:
            self.canvas.itemconfig(f"node_{node}", fill=self.colors['node'])
        
        if algorithm in ["bfs", "dfs"]:
            self.graph.animate_traversal(algorithm, start_node, self.canvas, 
                                       self.node_positions, self.result_text, self.colors)
        elif algorithm == "dijkstra":
            self.run_dijkstra(start_node)

    def run_dijkstra(self, start_node):
        # Dijkstra's algorithm implementation
        distances = {node: float('inf') for node in self.node_positions}
        distances[start_node] = 0
        predecessors = {node: None for node in self.node_positions}
        unvisited = set(self.node_positions.keys())
        
        while unvisited:
            current = min(unvisited, key=lambda node: distances[node])
            unvisited.remove(current)
            
            # Highlight current node
            self.canvas.itemconfig(f"node_{current}", fill=self.colors['current'])
            self.result_text.insert(ctk.END, f"Visiting {current} (distance: {distances[current]})\n")
            self.update()
            self.after(self.speed_scale.get())
            
            for neighbor in self.graph.graph.get(current, []):
                edge_weight = self.graph.weights.get((current, neighbor), 1)
                new_dist = distances[current] + edge_weight
                
                if new_dist < distances[neighbor]:
                    distances[neighbor] = new_dist
                    predecessors[neighbor] = current
                    
                    # Highlight edge relaxation
                    self.canvas.itemconfig(f"edge_{current}_{neighbor}", fill=self.colors['path'])
                    self.update()
                    self.after(self.speed_scale.get())
            
            # Mark node as visited
            self.canvas.itemconfig(f"node_{current}", fill=self.colors['visited'])
        
        # Display shortest paths
        self.result_text.insert(ctk.END, "\nShortest paths:\n")
        for node in sorted(self.node_positions.keys()):
            if node != start_node:
                path = self.get_path(start_node, node, predecessors)
                self.result_text.insert(ctk.END, f"To {node}: {path} (distance: {distances[node]})\n")

    def get_path(self, start, end, predecessors):
        path = []
        current = end
        while current is not None:
            path.append(current)
            current = predecessors[current]
        return ' -> '.join(reversed(path))

    def clear_canvas(self):
        self.graph = Graph()
        self.node_positions = {}
        self.canvas.delete("all")
        self.result_text.delete("1.0", ctk.END)
        self.graph_input.delete("1.0", ctk.END)
        self.start_node_entry.delete(0, ctk.END)

if __name__ == "__main__":
    app = GraphVisualizer()
    app.mainloop()