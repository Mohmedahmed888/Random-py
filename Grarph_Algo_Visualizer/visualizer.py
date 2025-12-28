import customtkinter as ctk
import tkinter as tk
import json
import math
from collections import deque
from graph.graph import Graph
from graph.algorithms import GraphAlgorithms h

class GraphVisualizer(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Window setup
        self.title("Graph Traversal Visualizer")
        self.geometry("1200x800")
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")
        
        # Graph data
        self.graph = Graph(self)
        self.algorithms = GraphAlgorithms(self.graph, self)
        self.node_positions = {}
        self.node_radius = 20
        self.dragged_node = None
        self.edge_start = None
        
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
        algorithms = [
            ("BFS", "bfs"),
            ("DFS", "dfs"),
            ("Dijkstra", "dijkstra"),
            ("A*", "astar"),
            ("Kruskal (MST)", "kruskal"),
            ("Floyd-Warshall", "floyd")
        ]
        for text, value in algorithms:
            ctk.CTkRadioButton(control_frame, text=text, variable=self.algorithm_var, value=value).pack(anchor=ctk.W)
        
        # Start node
        ctk.CTkLabel(control_frame, text="Start Node:").pack(pady=(10, 0))
        self.start_node_entry = ctk.CTkEntry(control_frame)
        self.start_node_entry.pack()
        
        # Goal node (for A*)
        ctk.CTkLabel(control_frame, text="Goal Node (for A*):").pack(pady=(10, 0))
        self.goal_node_entry = ctk.CTkEntry(control_frame)
        self.goal_node_entry.pack()
        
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
        
        # Canvas bindings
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
        self.goal_node_entry.insert(0, "J")
        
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
        self.graph.from_dict(sample_graph)
        self.draw_graph()
    
    def draw_graph(self):
        self.canvas.delete("all")
        
        # Draw edges
        for u, v, weight in self.graph.get_edges():
            self.draw_edge(u, v, weight)
        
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
    
    def draw_edge(self, u, v, weight=1):
        x1, y1 = self.node_positions[u]
        x2, y2 = self.node_positions[v]
        
        # Calculate direction vector
        dx, dy = x2 - x1, y2 - y1
        dist = math.sqrt(dx**2 + dy**2)
        dx, dy = dx/dist, dy/dist
        
        # Adjust start and end points
        start_x = x1 + dx * self.node_radius
        start_y = y1 + dy * self.node_radius
        end_x = x2 - dx * self.node_radius
        end_y = y2 - dy * self.node_radius
        
        # Draw edge
        self.canvas.create_line(
            start_x, start_y, end_x, end_y,
            fill=self.colors['edge'], width=2, arrow=tk.LAST, tags=f"edge_{u}_{v}"
        )
        
        # Draw weight
        if weight != 1:
            self.canvas.create_text(
                (start_x + end_x)/2, (start_y + end_y)/2,
                text=str(weight), fill=self.colors['weight'],
                font=('Arial', 10, 'bold'), tags=f"weight_{u}_{v}"
            )
    
    def handle_click(self, event):
        # Check if clicked on existing node
        for node, (x, y) in self.node_positions.items():
            if (x - event.x)**2 + (y - event.y)**2 <= self.node_radius**2:
                self.dragged_node = node
                return
        
        # Create new node
        node_id = self.get_new_node_id()
        self.node_positions[node_id] = (event.x, event.y)
        self.graph.add_node(node_id)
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
                        # Add edge if not already exists
                        if node not in self.graph.graph[self.edge_start]:
                            self.graph.add_edge(self.edge_start, node)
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
            self.graph = Graph(self)
            self.algorithms = GraphAlgorithms(self.graph, self)
            self.node_positions = {}
            self.graph.from_dict(graph_data)
            self.auto_layout_nodes()
            self.draw_graph()
        except Exception as e:
            self.result_text.delete("1.0", ctk.END)
            self.result_text.insert(ctk.END, f"Error loading graph: {str(e)}")
    
    def auto_layout_nodes(self):
        level_height = 100
        levels = {}
        queue = deque()
        
        start_node = next(iter(self.graph.graph.keys()), None)
        if start_node:
            queue.append((start_node, 0))
        
        while queue:
            node, level = queue.popleft()
            if node not in levels:
                levels[node] = level
                for neighbor in self.graph.graph.get(node, []):
                    queue.append((neighbor, level + 1))
        
        max_level = max(levels.values()) if levels else 0
        for level in range(max_level + 1):
            level_nodes = [n for n, l in levels.items() if l == level]
            x_spacing = 800 / (len(level_nodes) + 1)
            
            for i, node in enumerate(level_nodes):
                x = x_spacing * (i + 1)
                y = 50 + level * level_height
                self.node_positions[node] = (x, y)
    
    def save_graph(self):
        graph_dict = self.graph.to_dict()
        self.graph_input.delete("1.0", ctk.END)
        self.graph_input.insert("1.0", json.dumps(graph_dict, indent=2))
    
    def run_algorithm(self):
        self.result_text.delete("1.0", ctk.END)
        algorithm = self.algorithm_var.get()
        
        # Reset colors
        self.reset_colors()
        
        if algorithm in ["bfs", "dfs"]:
            start_node = self.start_node_entry.get()
            if start_node not in self.node_positions:
                self.result_text.insert(ctk.END, f"Start node '{start_node}' not found!")
                return
            
            self.result_text.insert(ctk.END, f"Running {algorithm.upper()} from {start_node}:\n")
            if algorithm == "bfs":
                self.algorithms.bfs(start_node)
            else:
                self.algorithms.dfs(start_node)
        
        elif algorithm == "dijkstra":
            start_node = self.start_node_entry.get()
            if start_node not in self.node_positions:
                self.result_text.insert(ctk.END, f"Start node '{start_node}' not found!")
                return
            
            self.result_text.insert(ctk.END, f"Running Dijkstra from {start_node}:\n")
            self.algorithms.dijkstra(start_node)
        
        elif algorithm == "astar":
            start_node = self.start_node_entry.get()
            goal_node = self.goal_node_entry.get()
            if start_node not in self.node_positions or goal_node not in self.node_positions:
                self.result_text.insert(ctk.END, "Start or goal node not found!")
                return
            
            def heuristic(u, v):
                x1, y1 = self.node_positions[u]
                x2, y2 = self.node_positions[v]
                return math.sqrt((x2-x1)**2 + (y2-y1)**2)
            
            self.result_text.insert(ctk.END, f"Running A* from {start_node} to {goal_node}:\n")
            self.algorithms.astar(start_node, goal_node, heuristic)
        
        elif algorithm == "kruskal":
            self.result_text.insert(ctk.END, "Running Kruskal's algorithm:\n")
            self.algorithms.kruskal()
        
        elif algorithm == "floyd":
            self.result_text.insert(ctk.END, "Running Floyd-Warshall algorithm:\n")
            self.algorithms.floyd_warshall()
    
    def reset_colors(self):
        for node in self.node_positions:
            self.canvas.itemconfig(f"node_{node}", fill=self.colors['node'])
        for u, v, _ in self.graph.get_edges():
            self.canvas.itemconfig(f"edge_{u}_{v}", fill=self.colors['edge'])
    
    def clear_canvas(self):
        self.graph = Graph(self)
        self.algorithms = GraphAlgorithms(self.graph, self)
        self.node_positions = {}
        self.canvas.delete("all")
        self.result_text.delete("1.0", ctk.END)
        self.graph_input.delete("1.0", ctk.END)
        self.start_node_entry.delete(0, ctk.END)
        self.goal_node_entry.delete(0, ctk.END)