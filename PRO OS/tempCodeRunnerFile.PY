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
        
        self.create_widgets()
    
    def create_widgets(self):
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.input_tab = self.tabview.add("Input")
        self.setup_input_tab()
        
        self.results_tab = self.tabview.add("Results")
        self.setup_results_tab()
        
        self.visualization_tab = self.tabview.add("Visualization")
        self.setup_visualization_tab()
    
    def setup_input_tab(self):
        info_label = ctk.CTkLabel(
            self.input_tab, 
            text=" input.txt  ادخل البيانات ", 
            font=ctk.CTkFont(size=14)
        )
        info_label.pack(pady=10)

        button_frame = ctk.CTkFrame(self.input_tab)
        button_frame.pack(pady=10)
        
        ctk.CTkButton(
            button_frame, 
            text="Generate Processes (from input.txt)", 
            command=self.generate_processes
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            button_frame, 
            text="Run Selected Algorithm", 
            command=self.run_selected_algorithm
        ).pack(side="left", padx=10)
        
        self.algorithm_var = ctk.StringVar()
        self.algorithm_menu = ctk.CTkOptionMenu(
            button_frame, 
            values=["FCFS", "Round Robin", "Preemptive SRTF"], 
            variable=self.algorithm_var, 
            command=self.algorithm_selected
        )
        self.algorithm_menu.set("FCFS")
        self.algorithm_menu.pack(side="left", padx=10)
        
        self.tree_frame = ctk.CTkFrame(self.input_tab)
        self.tree_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.tree = ttk.Treeview(
            self.tree_frame,
            columns=("ID", "Arrival", "Burst", "Priority"),
            show="headings"
        )
        self.tree.heading("ID", text="Process ID")
        self.tree.heading("Arrival", text="Arrival Time")
        self.tree.heading("Burst", text="Burst Time")
        self.tree.heading("Priority", text="Priority")
        
        self.tree.pack(fill="both", expand=True)
    
    def setup_results_tab(self):
        self.results_text = ctk.CTkTextbox(self.results_tab, wrap="word")
        self.results_text.pack(fill="both", expand=True, padx=20, pady=20)
    
    def setup_visualization_tab(self):
        self.figure = plt.Figure(figsize=(10, 5))
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.visualization_tab)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
    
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
    
    def algorithm_selected(self, choice):
        # هنا يتم تحديد الخوارزمية التي سيتم تنفيذها بناءً على الاختيار
        print(f"Selected Algorithm: {choice}")
    
    def run_selected_algorithm(self):
        if self.arrival_times is None:
            self.show_error("Please generate processes first.")
            return
        
        selected_algorithm = self.algorithm_var.get()
        
        if selected_algorithm == "FCFS":
            fcfs_exec, fcfs_tat, fcfs_wt = self.fcfs()
            self.show_results(fcfs_exec, fcfs_tat, fcfs_wt)
            self.update_visualization(fcfs_exec, "First Come First Serve")
        
        elif selected_algorithm == "Round Robin":
            rr_exec, rr_tat, rr_wt = self.round_robin()
            self.show_results(rr_exec, rr_tat, rr_wt)
            self.update_visualization(rr_exec, "Round Robin Scheduling")
        
        elif selected_algorithm == "Preemptive SRTF":
            srtf_exec, srtf_tat, srtf_wt = self.preemptive_srtf()
            self.show_results(srtf_exec, srtf_tat, srtf_wt)
            self.update_visualization(srtf_exec, "Preemptive SRTF Scheduling")
    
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
        pass  # You can implement the SRTF algorithm here
    
    def show_results(self, execution_order, avg_tat, avg_wt):
        self.results_text.delete("1.0", "end")
        
        # إضافة عنوان لنتائج العمليات
        self.results_text.insert("end", "Process Scheduling Results:\n")
        self.results_text.insert("end", "="*50 + "\n")
        
        # تنسيق الأعمدة بشكل جدولي
        self.results_text.insert("end", "{:<10} {:<20} {:<15} {:<15} {:<15}\n".format(
            "Process", "Arrival Time", "Start Time", "End Time", "Turnaround Time"))
        self.results_text.insert("end", "-"*70 + "\n")
        
        # عرض تفاصيل كل عملية في صفوف
        for i, start, end in execution_order:
            turnaround_time = end - self.arrival_times[i]
            self.results_text.insert(
                "end", 
                "{:<10} {:<20} {:<15} {:<15} {:<15}\n".format(
                    f"P{i+1}",
                    f"{self.arrival_times[i]:.2f}",
                    f"{start:.2f}",
                    f"{end:.2f}",
                    f"{turnaround_time:.2f}"
                )
            )
        
        # إضافة المتوسطات
        self.results_text.insert("end", "-"*70 + "\n")
        self.results_text.insert("end", f"\nAverage Turnaround Time: {avg_tat:.2f}\n")
        self.results_text.insert("end", f"Average Waiting Time: {avg_wt:.2f}\n")
    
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

if __name__ == "__main__":
    app = ProcessSchedulerApp()
    app.mainloop()
