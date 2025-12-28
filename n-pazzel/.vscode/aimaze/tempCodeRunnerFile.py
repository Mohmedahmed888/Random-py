from pyamaze import maze, agent, COLOR, textLabel
from queue import PriorityQueue

# Heuristic function: Manhattan distance between the current cell and the goal cell (1,1)
def heuristic(cell):
    x, y = cell