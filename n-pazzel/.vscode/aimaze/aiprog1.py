import tkinter as tk

class Graph:
    def __init__(self):  # تم تصحيح اسم الدالة
        self.graph = {}

    def add_edge(self, u, v):
        if u not in self.graph:
            self.graph[u] = []
        self.graph[u].append(v)

    def bfs(self, start_node, canvas, node_positions, result_text):
        visited = set()
        queue = [start_node]

        while queue:
            v = queue.pop(0)  # إزالة العنصر الأول من الطابور
            if v not in visited:
                visited.add(v)
                x, y = node_positions[v]

                # رسم العقدة الحالية
                canvas.create_oval(x - 15, y - 15, x + 15, y + 15, fill='yellow')
                canvas.create_text(x, y, text=str(v), fill='black')

                # تحديث النتيجة
                result_text.insert(tk.END, f"{v} ")

                canvas.update()
                canvas.after(500)  # تأخير بسيط للتأثير المرئي

                for neighbour in self.graph.get(v, []):
                    if neighbour not in visited:
                        queue.append(neighbour)

class BFSGUI:
    def __init__(self, master):  # تم تصحيح اسم الدالة
        self.master = master
        master.title("BFS Graph Traversal")

        self.graph_label = tk.Label(master, text="Enter your graph (e.g., {'A': ['B', 'C'], ...})", bg="white", fg="black")
        self.graph_entry = tk.Entry(master, width=50, bg="white", fg="black")
        self.start_node_label = tk.Label(master, text="Start Node:", bg="white", fg="black")
        self.start_node_entry = tk.Entry(master, width=10, bg="white", fg="black")
        self.bfs_button = tk.Button(master, text="Run BFS", command=self.run_bfs, bg="yellow", fg="black")
        self.result_label = tk.Label(master, text="Traversal Result:", bg="white", fg="black")
        self.result_text = tk.Text(master, height=10, width=50, bg="white", fg="black")

        self.graph_label.grid(row=0, column=0, sticky="w")
        self.graph_entry.grid(row=0, column=1, padx=5, pady=5)
        self.start_node_label.grid(row=1, column=0, sticky="w")
        self.start_node_entry.grid(row=1, column=1, padx=5, pady=5)
        self.bfs_button.grid(row=2, column=0, columnspan=2, pady=10)
        self.result_label.grid(row=3, column=0, sticky="w")
        self.result_text.grid(row=3, column=1, padx=5, pady=5)

        self.graph_entry.insert(tk.END, "{'A': ['B', 'C'], 'B': ['D', 'E'], 'C': ['F', 'G'], 'D': ['H'], 'E': ['I'], 'F': ['J'], 'G': ['W'], 'H': [], 'I': [], 'J': [], 'W': []}")

        self.canvas = tk.Canvas(master, width=800, height=600, bg="white")
        self.canvas.grid(row=4, column=0, columnspan=2, pady=10)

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

    def run_bfs(self):
        graph_str = self.graph_entry.get()

        try:
            graph = eval(graph_str)
        except:
            self.result_text.delete("1.0", tk.END)
            self.result_text.insert(tk.END, "Error in graph input!")
            return

        start_node = self.start_node_entry.get()

        self.graph = Graph()
        for u in graph:
            for v in graph[u]:
                self.graph.add_edge(u, v)

        self.draw_graph(graph)

        self.result_text.delete("1.0", tk.END)
        self.graph.bfs(start_node, self.canvas, self.node_positions, self.result_text)

    def draw_graph(self, graph):
        self.canvas.delete("all")

        for u in graph:
            x1, y1 = self.node_positions[u]
            self.canvas.create_oval(x1 - 15, y1 - 15, x1 + 15, y1 + 15, fill='white')
            self.canvas.create_text(x1, y1, text=str(u), fill='black')

            for v in graph[u]:
                x2, y2 = self.node_positions[v]
                self.canvas.create_oval(x2 - 15, y2 - 15, x2 + 15, y2 + 15, fill='white')
                self.canvas.create_text(x2, y2, text=str(v), fill='black')
                self.canvas.create_line(x1, y1, x2, y2, fill='black')

if __name__ == "__main__":
    root = tk.Tk()
    app = BFSGUI(root)
    root.mainloop()
