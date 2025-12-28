import tkinter as tk
from tkinter.colorchooser import askcolor
from graph import Graph

class DFSGUI:
    def __init__(self, master):
        self.master = master
        master.title("Graph Traversal")

        # Define labels, entries, and buttons
        self.graph_label = tk.Label(master, text="Enter your graph (e.g., {'A': ['B', 'C'], ...})", bg="white", fg="black")
        self.graph_entry = tk.Entry(master, width=50, bg="white", fg="black")
        self.start_node_label = tk.Label(master, text="Start Node:", bg="white", fg="black")
        self.start_node_entry = tk.Entry(master, width=10, bg="white", fg="black")
        self.dfs_button = tk.Button(master, text="Run DFS", command=self.run_dfs, bg="yellow", fg="black")
        self.bfs_button = tk.Button(master, text="Run BFS", command=self.run_bfs, bg="cyan", fg="black")
        self.result_label = tk.Label(master, text="Traversal Result:", bg="white", fg="black")
        self.result_text = tk.Text(master, height=10, width=50, bg="white", fg="black")

        # Buttons to select colors
        self.node_color_button = tk.Button(master, text="Select Node Color", command=self.select_node_color, bg="lightgreen", fg="black")
        self.edge_color_button = tk.Button(master, text="Select Edge Color", command=self.select_edge_color, bg="lightblue", fg="black")
        self.line_color_button = tk.Button(master, text="Select Line Color", command=self.select_line_color, bg="lightcoral", fg="black")

        self.graph_label.grid(row=0, column=0, sticky="w")
        self.graph_entry.grid(row=0, column=1, padx=5, pady=5)
        self.start_node_label.grid(row=1, column=0, sticky="w")
        self.start_node_entry.grid(row=1, column=1, padx=5, pady=5)
        self.dfs_button.grid(row=2, column=0, pady=10)
        self.bfs_button.grid(row=2, column=1, pady=10)
        self.result_label.grid(row=3, column=0, sticky="w")
        self.result_text.grid(row=3, column=1, padx=5, pady=5)
        self.node_color_button.grid(row=4, column=0, pady=10)
        self.edge_color_button.grid(row=4, column=1, pady=10)
        self.line_color_button.grid(row=5, column=0, pady=10)

        self.graph_entry.insert(tk.END, "{'A': ['B', 'C'], 'B': ['D', 'E'], 'C': ['F', 'G'], 'D': ['H'], 'E': ['I'], 'F': ['J'], 'G': ['W'], 'H': [], 'I': [], 'J': [], 'W': []}")

        self.canvas = tk.Canvas(master, width=800, height=600, bg="white")
        self.canvas.grid(row=6, column=0, columnspan=2, pady=10)

        self.node_positions = {
            'A': (400, 100),
            'B': (300, 200),
            'C': (500, 200),
            'D': (250, 300),
            'E': (350, 300),
            'F': (450, 300),
            'G': (550, 300),
            'H': (250, 400),
            'I': (350, 400),
            'J': (450, 400),
            'W': (550, 400),
        }

        self.graph = None
        self.node_color = 'white'  # Default node color
        self.edge_color = 'black'  # Default edge color
        self.line_color = 'red'   # Default line color for animations

    def select_node_color(self):
        color = askcolor()[1]
        if color:
            self.node_color = color

    def select_edge_color(self):
        color = askcolor()[1]
        if color:
            self.edge_color = color

    def select_line_color(self):
        color = askcolor()[1]
        if color:
            self.line_color = color

    def run_dfs(self):
        self.run_algorithm(lambda start_node, canvas, node_positions, result_text, node_color, edge_color, line_color: 
                         self.graph.dfs(start_node, canvas, node_positions, result_text, node_color, edge_color, line_color))

    def run_bfs(self):
        self.run_algorithm(lambda start_node, canvas, node_positions, result_text, node_color, edge_color, line_color: 
                         self.graph.bfs(start_node, canvas, node_positions, result_text, node_color, edge_color, line_color))

    def run_algorithm(self, algorithm):
        graph_str = self.graph_entry.get()

        try:
            graph = eval(graph_str)
        except Exception as e:
            self.result_text.delete("1.0", tk.END)
            self.result_text.insert(tk.END, f"Error in graph input: {e}")
            return

        start_node = self.start_node_entry.get()

        self.graph = Graph()
        for u in graph:
            for v in graph[u]:
                self.graph.add_edge(u, v)

        self.draw_graph(graph)

        self.result_text.delete("1.0", tk.END)
        if start_node not in graph:
            self.result_text.insert(tk.END, f"Start node '{start_node}' not found in graph.")
            return

        algorithm(start_node, self.canvas, self.node_positions, self.result_text, self.node_color, self.edge_color, self.line_color)

    def draw_graph(self, graph):
        self.canvas.delete("all")

        for u in graph:
            x1, y1 = self.node_positions[u]
            for v in graph[u]:
                x2, y2 = self.node_positions[v]
                dx, dy = x2 - x1, y2 - y1
                length = (dx**2 + dy**2)**0.5
                ux, uy = dx / length, dy / length

                start_x, start_y = x1 + 15 * ux, y1 + 15 * uy
                end_x, end_y = x2 - 15 * ux, y2 - 15 * uy

                self.canvas.create_line(start_x, start_y, end_x, end_y, fill=self.edge_color, width=2)

        for u in graph:
            x1, y1 = self.node_positions[u]
            self.canvas.create_oval(x1 - 15, y1 - 15, x1 + 15, y1 + 15, fill=self.node_color, outline="black")
            self.canvas.create_text(x1, y1, text=str(u), fill='black', font=('Arial', 12, 'bold')) 