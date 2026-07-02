# OOP Project
# Bryan Ogeh 20232905
# Harrison Asher 246240007
# Hiram Wilfred 246240029
# Esuime Marvelous 242030104
# Aliyu Sanusi 246240025


import tkinter as tk
from tkinter import messagebox
import json  # NEW: Library to save data to a file
import os  # NEW: Library to check if a file exists


# --- OOP CONCEPT 1: A Blueprint Class ---
class Task:
    def __init__(self, description):
        self.description = description


# --- OOP CONCEPT 2: The Main Application Class ---
class TaskManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Task Manager Pro")
        self.root.geometry("400x400")

        self.tasks = []

        # NEW: Automatically load saved tasks as soon as the app starts
        self.load_tasks()

        # --- GUI Setup ---
        self.title_label = tk.Label(root, text="My Task Manager", font=("Arial", 16, "bold"))
        self.title_label.pack(pady=10)

        self.task_entry = tk.Entry(root, width=35, font=("Arial", 12))
        self.task_entry.pack(pady=5)

        self.add_btn = tk.Button(root, text="Add New Task", bg="lightblue", command=self.add_task)
        self.add_btn.pack(pady=5)

        self.task_listbox = tk.Listbox(root, width=45, height=12, font=("Arial", 10))
        self.task_listbox.pack(pady=10)

        self.delete_btn = tk.Button(root, text="Delete Selected Task", bg="lightcoral", command=self.delete_task)
        self.delete_btn.pack(pady=5)

        # Refresh the screen so the loaded tasks actually show up
        self.update_gui_list()

    # --- Application Logic ---
    def add_task(self):
        task_text = self.task_entry.get()
        if task_text != "":
            new_task = Task(task_text)
            self.tasks.append(new_task)
            self.update_gui_list()
            self.task_entry.delete(0, tk.END)
            self.save_tasks()  # NEW: Auto-save every time we add
        else:
            messagebox.showwarning("Warning", "You must type a task first!")

    def delete_task(self):
        try:
            selected_index = self.task_listbox.curselection()[0]
            del self.tasks[selected_index]
            self.update_gui_list()
            self.save_tasks()  # NEW: Auto-save every time we delete
        except IndexError:
            messagebox.showwarning("Warning", "Please select a task to delete.")

    def update_gui_list(self):
        self.task_listbox.delete(0, tk.END)
        for task in self.tasks:
            self.task_listbox.insert(tk.END, f"• {task.description}")

    # --- NEW: SAVE AND LOAD LOGIC ---
    def save_tasks(self):
        # 1. Convert our Python Objects into a simple list of text
        task_data = [{"desc": task.description} for task in self.tasks]
        # 2. Write that text into a JSON file
        with open("my_tasks.json", "w") as file:
            json.dump(task_data, file)

    def load_tasks(self):
        # 1. Check if the save file actually exists first
        if os.path.exists("my_tasks.json"):
            # 2. Open the file and read the text
            with open("my_tasks.json", "r") as file:
                task_data = json.load(file)
                # 3. Turn that plain text BACK into Task Objects
                for item in task_data:
                    self.tasks.append(Task(item["desc"]))


# --- Program Entry Point ---
if __name__ == "__main__":
    window = tk.Tk()
    app = TaskManagerApp(window)
    window.mainloop()
