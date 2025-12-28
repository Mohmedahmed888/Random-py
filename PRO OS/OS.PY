import customtkinter as ctk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import numpy as np

class ProcessSchedulerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Process Scheduling Simulator")
        self.geometry("1200x800")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("green")
        self.arrival_times = None
        self.burst_times = None
        self.priorities = None
        self.algorithm_results = {}
        self.create_widgets()

    def create_widgets(self):
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=20)
        self.input_tab = self.tabview.add("Input")
        self.results_tab = self.tabview.add("Results")
        self.visualization_tab = self.tabview.add("Visualization")
        self.comparison_tab = self.tabview.add("Comparison")
        self.setup_input_tab()
        self.setup_results_tab()
        self.setup_visualization_tab()
        self.setup_comparison_tab()

    def setup_input_tab(self):
        ctk.CTkLabel(self.input_tab, text="input.txt ادخل البيانات", font=ctk.CTkFont(size=14)).pack(pady=10)
        button_frame = ctk.CTkFrame(self.input_tab)
        button_frame.pack(pady=10)
        ctk.CTkButton(button_frame, text="Generate Processes (from input.txt)", command=self.generate_processes).pack(side="left", padx=10)
        ctk.CTkButton(button_frame, text="Run Selected Algorithm", command=self.run_selected_algorithm).pack(side="left", padx=10)
        self.algorithm_var = ctk.StringVar(value="FCFS")
        ctk.CTkOptionMenu(button_frame, values=["FCFS", "Round Robin", "Preemptive SRTF", "Priority Scheduling"], variable=self.algorithm_var).pack(side="left", padx=10)
        self.tree_frame = ctk.CTkFrame(self.input_tab)
        self.tree_frame.pack(fill="both", expand=True, padx=20, pady=10)
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#2b2b2b", foreground="white", fieldbackground="#2b2b2b", rowheight=25, font=('Segoe UI', 12))
        style.configure("Treeview.Heading", background="#1f1f1f", foreground="white", font=('Segoe UI', 13, 'bold'))
        self.tree = ttk.Treeview(self.tree_frame, columns=("ID", "Arrival", "Burst", "Priority"), show="headings")
        self.tree.heading("ID", text="Process ID")
        self.tree.heading("Arrival", text="Arrival Time")
        self.tree.heading("Burst", text="Burst Time")
        self.tree.heading("Priority", text="Priority")
        self.tree.pack(fill="both", expand=True)

    def setup_results_tab(self):
        self.results_tree_frame = ctk.CTkFrame(self.results_tab)
        self.results_tree_frame.pack(fill="both", expand=True, padx=20, pady=20)
        self.results_tree = ttk.Treeview(self.results_tree_frame, columns=("ID", "Arrival", "Start", "End", "Turnaround"), show="headings")
        self.results_tree.heading("ID", text="Process ID")
        self.results_tree.heading("Arrival", text="Arrival Time")
        self.results_tree.heading("Start", text="Start Time")
        self.results_tree.heading("End", text="End Time")
        self.results_tree.heading("Turnaround", text="Turnaround Time")
        self.results_tree.pack(fill="both", expand=True)
        self.avg_label = ctk.CTkLabel(self.results_tab, text="", font=ctk.CTkFont(size=14))
        self.avg_label.pack(pady=10)

    def setup_visualization_tab(self):
        self.figure = plt.Figure(figsize=(10, 5))
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.visualization_tab)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def setup_comparison_tab(self):
        self.comparison_tree_frame = ctk.CTkFrame(self.comparison_tab)
        self.comparison_tree_frame.pack(fill="both", expand=True, padx=20, pady=10)
        self.comparison_tree = ttk.Treeview(self.comparison_tree_frame, columns=("Algorithm", "AvgTurnaround", "AvgWaiting"), show="headings")
        self.comparison_tree.heading("Algorithm", text="Algorithm")
        self.comparison_tree.heading("AvgTurnaround", text="Avg Turnaround Time")
        self.comparison_tree.heading("AvgWaiting", text="Avg Waiting Time")
        self.comparison_tree.pack(fill="both", expand=True)
        self.comparison_fig = plt.Figure(figsize=(10, 4))
        self.comparison_canvas = FigureCanvasTkAgg(self.comparison_fig, master=self.comparison_tab)
        self.comparison_canvas.get_tk_widget().pack(fill="both", expand=True)
        ctk.CTkButton(self.comparison_tab, text="Run All Algorithms and Compare", command=self.run_all_algorithms).pack(pady=10)

    def generate_processes(self):
        try:
            with open("input.txt") as file:
                num_processes = int(file.readline())
                arrival_mean, arrival_sd = map(float, file.readline().split())
                burst_mean, burst_sd = map(float, file.readline().split())
                priority_lambda = float(file.readline())

            self.arrival_times = np.random.normal(arrival_mean, arrival_sd, num_processes)
            self.burst_times = np.random.normal(burst_mean, burst_sd, num_processes)
            self.priorities = np.random.poisson(priority_lambda, num_processes)

            self.update_process_table()

        except Exception as e:
            self.show_error(f"Error reading from input.txt: {str(e)}")

    def update_process_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for i in range(len(self.arrival_times)):
            self.tree.insert(
                "",
                "end",
                values=(f"P{i+1}",
                        f"{self.arrival_times[i]:.2f}",
                        f"{self.burst_times[i]:.2f}",
                        f"{self.priorities[i]}")
            )

    def run_selected_algorithm(self):
        if self.arrival_times is None:
            self.show_error("Please generate processes first.")
            return

        selected_algorithm = self.algorithm_var.get()

        if selected_algorithm == "FCFS":
            fcfs_exec, fcfs_tat, fcfs_wt = self.fcfs()
            self.show_results(fcfs_exec, fcfs_tat, fcfs_wt)
            self.update_visualization(fcfs_exec, "First Come First Serve")
            self.algorithm_results["FCFS"] = (fcfs_tat, fcfs_wt)

        elif selected_algorithm == "Round Robin":
            rr_exec, rr_tat, rr_wt = self.round_robin()
            self.show_results(rr_exec, rr_tat, rr_wt)
            self.update_visualization(rr_exec, "Round Robin Scheduling")
            self.algorithm_results["Round Robin"] = (rr_tat, rr_wt)

        elif selected_algorithm == "Preemptive SRTF":
            srtf_exec, srtf_tat, srtf_wt = self.preemptive_srtf()
            self.show_results(srtf_exec, srtf_tat, srtf_wt)
            self.update_visualization(srtf_exec, "Preemptive SRTF Scheduling")
            self.algorithm_results["Preemptive SRTF"] = (srtf_tat, srtf_wt)

        elif selected_algorithm == "Priority Scheduling":
            pri_exec, pri_tat, pri_wt = highest_priority_first(
                self.arrival_times.tolist(), 
                self.burst_times.tolist(), 
                self.priorities.tolist())
            self.show_results(pri_exec, pri_tat, pri_wt)
            self.update_visualization(pri_exec, "Priority Scheduling")
            self.algorithm_results["Priority Scheduling"] = (pri_tat, pri_wt)

        self.update_comparison_tab()

    def run_all_algorithms(self):
        if self.arrival_times is None: 
            self.show_error("Please generate processes first.")
            return
        
        current_algorithm = self.algorithm_var.get()
        
        progress_window = ctk.CTkToplevel(self)
        progress_window.title("Running Algorithms")
        progress_window.geometry("300x100")
        progress_label = ctk.CTkLabel(progress_window, text="Running all algorithms...")
        progress_label.pack(pady=5)
        progress_bar = ctk.CTkProgressBar(progress_window)
        progress_bar.pack(pady=5, padx=20, fill="x")
        progress_bar.set(0)
        
        algorithms = ["FCFS", "Round Robin", "Preemptive SRTF", "Priority Scheduling"]
        for i, algo in enumerate(algorithms):
            progress_bar.set((i+1)/len(algorithms))
            progress_label.configure(text=f"Running {algo}... ({i+1}/{len(algorithms)})")
            progress_window.update()
            
            self.algorithm_var.set(algo)
            self.run_selected_algorithm()
            self.update()
        
        progress_window.destroy()
        self.algorithm_var.set(current_algorithm)
        self.tabview.set("Comparison")

    def update_comparison_tab(self):
        for item in self.comparison_tree.get_children():
            self.comparison_tree.delete(item)

        for algo, (tat, wt) in self.algorithm_results.items():
            self.comparison_tree.insert(
                "",
                "end",
                values=(algo, f"{tat:.2f}", f"{wt:.2f}")
            )

        self.update_comparison_chart()

    def update_comparison_chart(self):
        self.comparison_fig.clear()
        ax = self.comparison_fig.add_subplot(111)

        if not self.algorithm_results:
            return

        algorithms = list(self.algorithm_results.keys())
        tat_values = [result[0] for result in self.algorithm_results.values()]
        wt_values = [result[1] for result in self.algorithm_results.values()]

        x = range(len(algorithms))
        width = 0.35

        ax.bar(x, tat_values, width, label='Average Turnaround Time')
        ax.bar([p + width for p in x], wt_values, width, label='Average Waiting Time')

        ax.set_xlabel('Algorithms')
        ax.set_ylabel('Time')
        ax.set_title('Comparison of Scheduling Algorithms')
        ax.set_xticks([p + width/2 for p in x])
        ax.set_xticklabels(algorithms)
        ax.legend()

        self.comparison_canvas.draw()

    def fcfs(self):
        num_processes = len(self.arrival_times)
        sorted_processes = sorted(range(num_processes), key=lambda i: self.arrival_times[i])
        current_time = 0
        total_turnaround = 0
        total_waiting = 0
        execution_order = []

        for i in sorted_processes:
            if self.arrival_times[i] > current_time:
                current_time = self.arrival_times[i]
            execution_order.append((i, current_time, current_time + self.burst_times[i]))
            turnaround = (current_time + self.burst_times[i]) - self.arrival_times[i]
            waiting = turnaround - self.burst_times[i]
            total_turnaround += turnaround
            total_waiting += waiting
            current_time += self.burst_times[i]

        avg_turnaround = total_turnaround / num_processes
        avg_waiting = total_waiting / num_processes
        return execution_order, avg_turnaround, avg_waiting

    def round_robin(self):
        quantum = 2
        n = len(self.arrival_times)
        remaining = self.burst_times.copy()
        complete = [False] * n
        time = 0
        executed = []
        waiting_time = [0] * n
        turnaround_time = [0] * n

        processes = [(i, self.arrival_times[i], self.burst_times[i]) for i in range(n)]
        processes.sort(key=lambda x: x[1])
        time = min(self.arrival_times)
        ready_queue = []
        visited = [False] * n

        while not all(complete):
            for i, arrival, _ in processes:
                if arrival <= time and not visited[i]:
                    ready_queue.append(i)
                    visited[i] = True

            if not ready_queue:
                time += 0.1
                time = round(time, 1)
                continue

            current = ready_queue.pop(0)
            exec_start = time
            exec_time = min(quantum, remaining[current])
            time += exec_time
            time = round(time, 1)
            remaining[current] -= exec_time
            executed.append((current, exec_start, time))

            for i, arrival, _ in processes:
                if arrival <= time and not visited[i]:
                    ready_queue.append(i)
                    visited[i] = True

            if remaining[current] > 0:
                ready_queue.append(current)
            else:
                complete[current] = True
                turnaround_time[current] = time - self.arrival_times[current]
                waiting_time[current] = turnaround_time[current] - self.burst_times[current]

        avg_tat = sum(turnaround_time) / n
        avg_wt = sum(waiting_time) / n
        return executed, avg_tat, avg_wt

    def preemptive_srtf(self):
        n = len(self.arrival_times)
        remaining_time = self.burst_times.copy()
        complete = [False] * n
        current_time = 0
        executed = []
        waiting_time = [0] * n
        turnaround_time = [0] * n

        while not all(complete):
            ready = []
            for i in range(n):
                if not complete[i] and self.arrival_times[i] <= current_time:
                    ready.append((i, remaining_time[i]))

            if not ready:
                current_time += 0.1
                current_time = round(current_time, 1)
                continue

            ready.sort(key=lambda x: x[1])
            current_process = ready[0][0]
            exec_time = 0.1
            start_time = current_time
            end_time = current_time + exec_time
            executed.append((current_process, start_time, end_time))
            remaining_time[current_process] -= exec_time
            current_time = end_time

            if remaining_time[current_process] <= 0:
                complete[current_process] = True
                turnaround_time[current_process] = current_time - self.arrival_times[current_process]
                waiting_time[current_process] = turnaround_time[current_process] - self.burst_times[current_process]

        avg_tat = sum(turnaround_time) / n
        avg_wt = sum(waiting_time) / n
        return executed, avg_tat, avg_wt

    def show_results(self, execution_order, avg_tat, avg_wt):
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)

        for i, start, end in execution_order:
            turnaround = end - self.arrival_times[i]
            self.results_tree.insert(
                "",
                "end",
                values=(
                    f"P{i+1}",
                    f"{self.arrival_times[i]:.2f}",
                    f"{start:.2f}",
                    f"{end:.2f}",
                    f"{turnaround:.2f}"
                )
            )

        self.avg_label.configure(
            text=f"Average Turnaround Time: {avg_tat:.2f}    |    Average Waiting Time: {avg_wt:.2f}"
        )

    def update_visualization(self, execution_order, title):
        self.figure.clear()
        ax = self.figure.add_subplot(111)

        y_pos = range(len(execution_order))
        process_labels = [f"P{pid+1}" for pid, _, _ in execution_order]
        start_times = [start for _, start, _ in execution_order]
        durations = [end - start for _, start, end in execution_order]

        ax.barh(y_pos, durations, left=start_times, height=0.5, align='center')
        ax.set_yticks(y_pos)
        ax.set_yticklabels(process_labels)
        ax.set_xlabel('Time')
        ax.set_title(title)

        self.canvas.draw()

    def show_error(self, message):
        ctk.CTkMessagebox(
            title="Error",
            message=message,
            icon="cancel"
        )

    def save_results_to_file(self, execution_order, avg_tat, avg_wt, filename="output.txt"):
        try:
            with open(filename, "w") as file:
                file.write("Execution Order:\n")
                for i, start, end in execution_order:
                    file.write(f"P{i+1}: Start = {start:.2f}, End = {end:.2f}\n")
                file.write("\n")
                file.write(f"Average Turnaround Time: {avg_tat:.2f}\n")
                file.write(f"Average Waiting Time: {avg_wt:.2f}\n")
        except Exception as e:
            self.show_error(f"Error saving to file: {str(e)}")

def highest_priority_first(arrival_times, burst_times, priorities):
    current_time = min(arrival_times)
    total_turnaround_time = 0
    total_waiting_time = 0
    processes_completed = 0
    num_processes = len(arrival_times)

    process_list = []
    for i in range(num_processes):
        process_list.append({
            'arrival': arrival_times[i],
            'burst': burst_times[i],
            'priority': priorities[i]
        })

    processes_done = [False] * num_processes
    execution_order = []

    while processes_completed < num_processes:
        ready = []
        for i in range(num_processes):
            if process_list[i]['arrival'] <= current_time and not processes_done[i]:
                ready.append((i, process_list[i]))

        if not ready:
            current_time += 1
            continue

        ready.sort(key=lambda x: (-x[1]['priority'], x[1]['arrival']))
        i, process = ready[0]

        process['start'] = current_time
        process['finish'] = current_time + process['burst']
        process['turnaround'] = process['finish'] - process['arrival']
        process['waiting'] = process['start'] - process['arrival']

        total_turnaround_time += process['turnaround']
        total_waiting_time += process['waiting']

        execution_order.append((i, process['start'], process['finish']))

        current_time = process['finish']
        processes_done[i] = True
        processes_completed += 1

    avg_turnaround_time = total_turnaround_time / num_processes
    avg_waiting_time = total_waiting_time / num_processes

    return execution_order, avg_turnaround_time, avg_waiting_time

if __name__ == "__main__":
    app = ProcessSchedulerApp()
    app.mainloop()