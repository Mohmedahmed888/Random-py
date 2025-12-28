import tkinter as tk

class Graph:
    def __init__(self):
        self.graph = {}

    def add_edge(self, u, v):
        if u not in self.graph:
            self.graph[u] = []
        self.graph[u].append(v)

    def dfs_util(self, v, visited, canvas, node_positions, result_text, node_color, edge_color, line_color):
        visited.add(v)
        x, y = node_positions[v]

        # Use the selected color for the current node
        canvas.create_oval(x - 15, y - 15, x + 15, y + 15, fill=node_color, outline="black")
        canvas.create_text(x, y, text=str(v), fill='black', font=('Arial', 12, 'bold'))

        # Update the result text
        result_text.insert(tk.END, f"{v} ")

        canvas.update()
        canvas.after(500)  # Wait for 500 ms to add animation effect

        for neighbour in self.graph.get(v, []):
            if neighbour not in visited:
                # Draw a gradual line between nodes with the selected edge color
                x2, y2 = node_positions[neighbour]
                self.animate_edge(canvas, x, y, x2, y2, color=line_color)
                self.dfs_util(neighbour, visited, canvas, node_positions, result_text, node_color, edge_color, line_color)

    def animate_edge(self, canvas, x1, y1, x2, y2, steps=20, color='blue'):
        """Draw a gradual line between two nodes"""
        dx, dy = x2 - x1, y2 - y1
        length = (dx**2 + dy**2)**0.5
        ux, uy = dx / length, dy / length

        start_x, start_y = x1 + 15 * ux, y1 + 15 * uy
        end_x, end_y = x2 - 15 * ux, y2 - 15 * uy

        for i in range(steps + 1):
            x = start_x + (end_x - start_x) * i / steps
            y = start_y + (end_y - start_y) * i / steps
            canvas.create_line(start_x, start_y, x, y, fill=color, width=2)
            canvas.update()
            canvas.after(50)  # Delay for animation effect

    def dfs(self, start_node, canvas, node_positions, result_text, node_color, edge_color, line_color):
        visited = set()
        self.dfs_util(start_node, visited, canvas, node_positions, result_text, node_color, edge_color, line_color)

    def bfs(self, start_node, canvas, node_positions, result_text, node_color, edge_color, line_color):
        visited = set()
        queue = [start_node]

        while queue:
            v = queue.pop(0)
            if v not in visited:
                visited.add(v)
                x, y = node_positions[v]

                # Use the selected color for the current node
                canvas.create_oval(x - 15, y - 15, x + 15, y + 15, fill=node_color, outline="black")
                canvas.create_text(x, y, text=str(v), fill='black', font=('Arial', 12, 'bold'))

                # Update the result text
                result_text.insert(tk.END, f"{v} ")

                canvas.update()
                canvas.after(500)

                for neighbour in self.graph.get(v, []):
                    if neighbour not in visited:
                        # Draw a gradual line between nodes with the selected edge color
                        x2, y2 = node_positions[neighbour]
                        self.animate_edge(canvas, x, y, x2, y2, color=line_color)
                        queue.append(neighbour) 