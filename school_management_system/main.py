import tkinter as tk
from tkinter import messagebox
from school_system import SchoolSystem
from student import Student
from course import Course

system = SchoolSystem()


# ---------------- FUNCTIONS ---------------- #

def add_student():
    sid = entry_id.get()
    name = entry_name.get()
    age = entry_age.get()

    if sid and name and age:
        system.add_student(Student(sid, name, int(age)))
        messagebox.showinfo("Success", "Student Added")


def add_course():
    code = entry_course_code.get()
    name = entry_course_name.get()

    if code and name:
        system.add_course(Course(code, name))
        messagebox.showinfo("Success", "Course Added")


def search_student():
    sid = entry_search.get()
    student = system.find_student(sid)

    text.delete("1.0", tk.END)

    if student:
        text.insert(tk.END, student.display_info())
    else:
        text.insert(tk.END, "Student not found")


def add_grade():
    sid = entry_grade_id.get()
    course = entry_grade_course.get()
    grade = entry_grade_value.get()

    success = system.add_grade(sid, course, float(grade))

    if success:
        messagebox.showinfo("Success", "Grade Added")
    else:
        messagebox.showerror("Error", "Student not found")


# ---------------- GUI ---------------- #

root = tk.Tk()
root.title("School Management System")
root.geometry("600x650")

# Student
tk.Label(root, text="Student ID").pack()
entry_id = tk.Entry(root)
entry_id.pack()

tk.Label(root, text="Name").pack()
entry_name = tk.Entry(root)
entry_name.pack()

tk.Label(root, text="Age").pack()
entry_age = tk.Entry(root)
entry_age.pack()

tk.Button(root, text="Add Student", command=add_student).pack(pady=5)

# Course
tk.Label(root, text="Course Code").pack()
entry_course_code = tk.Entry(root)
entry_course_code.pack()

tk.Label(root, text="Course Name").pack()
entry_course_name = tk.Entry(root)
entry_course_name.pack()

tk.Button(root, text="Add Course", command=add_course).pack(pady=5)

# Search
tk.Label(root, text="Search Student ID").pack()
entry_search = tk.Entry(root)
entry_search.pack()

tk.Button(root, text="Search Student", command=search_student).pack(pady=5)

# Grade
tk.Label(root, text="Grade Student ID").pack()
entry_grade_id = tk.Entry(root)
entry_grade_id.pack()

tk.Label(root, text="Course Code").pack()
entry_grade_course = tk.Entry(root)
entry_grade_course.pack()

tk.Label(root, text="Grade").pack()
entry_grade_value = tk.Entry(root)
entry_grade_value.pack()

tk.Button(root, text="Add Grade", command=add_grade).pack(pady=5)

# Output box
text = tk.Text(root, height=15)
text.pack(pady=10)

root.mainloop()