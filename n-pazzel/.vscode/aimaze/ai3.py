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

    explored_cells = 0  # Counter for explored cells

    while not open_set.empty():
        current = open_set.get()[2]
        explored_cells += 1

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

    return path, explored_cells

# Main function to create and solve the maze
def main():
    while True:
        # Prompt user for difficulty level
        print("Choose a difficulty level:")
        print("1. Easy")
        print("2. Medium")
        print("3. Hard")
        
        try:
            level = int(input("Enter your choice (1, 2, 3): "))
            if level not in [1, 2, 3]:
                print("Invalid choice! Please enter 1, 2, or 3.")
                continue
        except ValueError:
            print("Invalid input! Please enter a numeric value (1, 2, 3).")
            continue

        # Determine the maze size based on the level
        if level == 1:
            size = 10
        elif level == 2:
            size = 20
        elif level == 3:
            size = 30

        while True:
            try:
                # Generate the maze
                m = maze(size, size)
                m.CreateMaze()

                # Solve the maze using A* algorithm
                path, explored_cells = a_star_solver(m)

                # Prompt user for agent color
                while True:
                    print("Choose an agent color:")
                    print("1. Black")
                    print("2. Red")
                    print("3. Green")
                    print("4. Yellow")
                    print("5. Blue")

                    try:
                        color_choice = int(input("Enter your choice (1-5): "))
                        color_map = {1: COLOR.black, 2: COLOR.red, 3: COLOR.green, 4: COLOR.yellow, 5: COLOR.blue}
                        if color_choice not in color_map:
                            print("Invalid color choice! Please choose a number between 1 and 5.")
                            continue
                        else:
                            agent_color = color_map[color_choice]
                            break
                    except ValueError:
                        print("Invalid input! Please enter a numeric value (1-5).")

                while True:
                    show_footprints = input("Show footprints? (y/n): ").strip().lower()
                    if show_footprints == "y":
                        show_footprints = True
                        break
                    elif show_footprints == "n":
                        print("You opted out of displaying footprints. The program will now exit. Goodbye!")
                        return
                    else:
                        print("Invalid input! Please answer with 'y' or 'n'.")
                        continue

                # Create an agent to visualize the solution
                a = agent(m, footprints=show_footprints, color=agent_color, filled=True)
                m.tracePath({a: path})

                # Display additional information
                textLabel(m, "A* Path Length", len(path) + 1)
                textLabel(m, "Cells Explored", explored_cells)

                # Run the visualization
                m.run()
                return
            except RuntimeError as e:
                if str(e) == "Restart":
                    continue
                else:
                    raise

# Corrected entry point
if __name__ == "__main__":
    main()
