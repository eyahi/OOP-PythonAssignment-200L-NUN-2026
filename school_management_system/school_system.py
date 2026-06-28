from student import Student
from course import Course


class SchoolSystem:
    def __init__(self):
        self.students = {}
        self.courses = {}

    def add_student(self, student):
        self.students[student.student_id] = student

    def add_course(self, course):
        self.courses[course.code] = course

    def find_student(self, student_id):
        return self.students.get(student_id)

    def add_grade(self, student_id, course_code, grade):
        student = self.find_student(student_id)
        if student:
            student.add_grade(course_code, grade)
            return True
        return False