from pyamaze import maze, agent, COLOR, textLabel
from queue import PriorityQueue

# Heuristic function: Manhattan distance between the current cell and the goal cell (1,1)
def heuristic(cell):
    x, y = cell
    return abs(x - 1) + abs(y - 1)

def a_star_solver(m):
    """Find the shortest path in the maze using A* algorithm."""
    start = (m.rows, m.cols)  # Start from the bottom-right corner

    # Initialize cost dictionaries
    g_score = {cell: float('inf') for cell in m.grid}
    g_score[start] = 0

    f_score = {cell: float('inf') for cell in m.grid}
    f_score[start] = heuristic(start)

    # Priority queue to manage open cells
    open_set = PriorityQueue()
    open_set.put((f_score[start], heuristic(start), start))

    # Dictionary to reconstruct the path
    came_from = {}

    while not open_set.empty():
        current = open_set.get()[2]

        # If we reach the goal, exit the loop
        if current == (1, 1):
            break

        # Explore neighbors
        for direction in "ESNW":
            if m.maze_map[current][direction]:
                if direction == 'E':
                    neighbor = (current[0], current[1] + 1)
                elif direction == 'W':
                    neighbor = (current[0], current[1] - 1)
                elif direction == 'N':
                    neighbor = (current[0] - 1, current[1])
                elif direction == 'S':
                    neighbor = (current[0] + 1, current[1])

                # Calculate the tentative g_score for the neighbor
                tentative_g_score = g_score[current] + 1

                # If this path to the neighbor is better, update scores
                if tentative_g_score < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g_score
                    f_score[neighbor] = tentative_g_score + heuristic(neighbor)
                    open_set.put((f_score[neighbor], heuristic(neighbor), neighbor))

    # Reconstruct the path
    path = {}
    cell = (1, 1)
    while cell != start:
        path[came_from[cell]] = cell
        cell = came_from[cell]

    return path

# Main function to create and solve the maze
def main():
    # Prompt user for difficulty level
    print("Choose a difficulty level:")
    print("1. Easy")
    print("2. Medium")
    print("3. Hard")
    
    level = int(input("Enter your choice (1, 2, 3): "))

    # Determine the maze size based on the level
    if level == 1:
        size = 10
    elif level == 2:
        size = 20
    elif level == 3:
        size = 30
    else:
        print("Invalid choice! Defaulting to Medium.")
        size = 10

    # Generate the maze
    m = maze(size, size)
    m.CreateMaze()

    # Solve the maze using A* algorithm
    path = a_star_solver(m)

    # Create an agent to visualize the solution
    a = agent(m, footprints=True, color=COLOR.blue, filled=True)
    m.tracePath({a: path})

    # Display the path length
    textLabel(m, "A* Path Length", len(path) + 1)

    # Run the visualization
    m.run()

# Corrected entry point
if __name__ == "__main__":
    main()
