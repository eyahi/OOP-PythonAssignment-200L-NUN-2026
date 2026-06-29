import tkinter as tk
import customtkinter as ctk

# --- System Settings (Dark Mode & Theme) ---
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("dark-blue")


# ==========================================
# 1. CORE LOGIC & ENCAPSULATION (The Model)
# ==========================================
class Course:
    """Demonstrates ENCAPSULATION by hiding and protecting course attributes."""
    def __init__(self, name, credit, grade):
        self._name = name
        self._credit = credit          # Protected internal variable
        self._grade = grade.upper()    # Protected internal variable

    # Encapsulation Getters and Setters
    @property
    def name(self):
        return self._name

    @property
    def credit(self):
        return self._credit

    @property
    def grade(self):
        return self._grade

    def get_grade_points(self):
        """Converts letter grades to numeric weights on a 5.0 scale."""
        grade_points = {"A": 5, "B": 4, "C": 3, "D": 2, "E": 1, "F": 0}
        return grade_points.get(self._grade, 0)


class GPACalculatorEngine:
    """Manages the collection of encapsulated Course objects."""
    def __init__(self):
        self.courses = []

    def clear_courses(self):
        self.courses = []

    def add_course(self, course):
        self.courses.append(course)

    def calculate_gpa(self):
        total_points = 0
        total_credits = 0

        for course in self.courses:
            total_points += course.get_grade_points() * course.credit
            total_credits += course.credit

        if total_credits == 0:
            return 0.0
        return total_points / total_credits


# ==========================================
# 2. APPLICATION WINDOW & CONTROLLER
# ==========================================
class GpaCalculatorApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Instantiate backend engine
        self.calculator = GPACalculatorEngine()
        self.ui_rows = []

        # Window Settings
        self.title("Simple GPA Calculator")
        self.geometry("440x580")

        # Automatically build the simplified GUI below
        self.setup_gui()

    def handle_calculation(self):
        """Extracts data polymorphically, feeds the engine, and updates UI."""
        self.calculator.clear_courses()
        
        for name_input, credit_input, grade_input in self.ui_rows:
            # POLYMORPHISM IN ACTION: 
            # We call '.get_value()' across completely different widget wrapper types uniformly.
            name = name_input.get_value()
            credit_str = credit_input.get_value()
            grade = grade_input.get_value()

            # Data conversion and simple validation
            try:
                credit = int(credit_str)
                # Reset border if successful
                credit_input.widget.configure(border_color=ctk.ThemeManager.theme["CTkEntry"]["border_color"])
            except ValueError:
                # Turn border red if invalid
                credit_input.widget.configure(border_color="red")
                continue

            # Instantiate encapsulated Course object and pass it to the engine
            course_obj = Course(name, credit, grade)
            self.calculator.add_course(course_obj)

        # Calculate and show final display
        final_gpa = self.calculator.calculate_gpa()
        self.label_gpa_value.configure(text=f"{final_gpa:.2f}")

    def add_course_row(self):
        """Dynamically builds a simplified input row row."""
        row_idx = len(self.ui_rows) + 1

        # Create GUI elements wrapped inside Polymorphic helper classes
        name_field = PolymorphicEntry(self.scrollable_frame, "e.g. CS101", 140)
        name_field.widget.grid(row=row_idx, column=0, padx=5, pady=5, sticky="ew")

        credit_field = PolymorphicEntry(self.scrollable_frame, "Credits", 70)
        credit_field.widget.grid(row=row_idx, column=1, padx=5, pady=5)

        grade_field = PolymorphicOptionMenu(self.scrollable_frame, ["A", "B", "C", "D", "E", "F"], 70)
        grade_field.widget.grid(row=row_idx, column=2, padx=5, pady=5)

        # Track the polymorphic row structures
        self.ui_rows.append((name_field, credit_field, grade_field))


    # ==========================================
    # 3. VISUAL LAYOUT METHOD (MOVED BELOW)
    # ==========================================
    def setup_gui(self):
        """Simplified UI element construction layout."""
        # Title Header
        self.label_title = ctk.CTkLabel(self, text="GPA Calculator", font=("Roboto Medium", 24))
        self.label_title.pack(pady=20)

        # Scrollable Box for Content
        self.scrollable_frame = ctk.CTkScrollableFrame(self, width=400, height=340, label_text="Your Courses")
        self.scrollable_frame.pack(pady=10, padx=20)
        self.scrollable_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # Simple Header Tags
        ctk.CTkLabel(self.scrollable_frame, text="Course", font=("Arial", 11, "bold")).grid(row=0, column=0, pady=5)
        ctk.CTkLabel(self.scrollable_frame, text="Credits", font=("Arial", 11, "bold")).grid(row=0, column=1, pady=5)
        ctk.CTkLabel(self.scrollable_frame, text="Grade", font=("Arial", 11, "bold")).grid(row=0, column=2, pady=5)

        # Populate two entry lines immediately
        self.add_course_row()
        self.add_course_row()

        # Action Buttons
        self.button_add = ctk.CTkButton(self, text="+ Add Course", command=self.add_course_row, fg_color="transparent", border_width=1)
        self.button_add.pack(pady=12)

        self.button_calculate = ctk.CTkButton(self, text="Calculate GPA", command=self.handle_calculation, font=("Arial", 14, "bold"))
        self.button_calculate.pack(pady=8)

        # Score Footer Area
        self.result_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.result_frame.pack(pady=20, padx=20, fill="x")

        self.label_gpa_text = ctk.CTkLabel(self.result_frame, text="Your GPA:", font=("Roboto Light", 18))
        self.label_gpa_text.pack(side="left", padx=20)

        self.label_gpa_value = ctk.CTkLabel(self.result_frame, text="0.00", font=("Roboto Medium", 42), text_color="#3B8ED0")
        self.label_gpa_value.pack(side="right", padx=20)


# ==========================================
# 4. POLYMORPHIC WIDGET INTERFACES
# ==========================================
class PolymorphicEntry:
    """Wrapper that adapts a standard CTkEntry field to our polymorphic interface."""
    def __init__(self, master, placeholder, width):
        self.widget = ctk.CTkEntry(master, placeholder_text=placeholder, width=width)
    
    def get_value(self):
        return self.widget.get()


class PolymorphicOptionMenu:
    """Wrapper that adapts a standard CTkOptionMenu dropdown to our polymorphic interface."""
    def __init__(self, master, values, width):
        self.widget = ctk.CTkOptionMenu(master, values=values, width=width)
        self.widget.set("A")
        
    def get_value(self):
        return self.widget.get()


# --- Main Loop Execution ---
if __name__ == "__main__":
    app = GpaCalculatorApp()
    app.mainloop()