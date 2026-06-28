from person import Person


class Student(Person):
    def __init__(self, student_id, name, age):
        super().__init__(name, age)
        self.student_id = student_id
        self.courses = []
        self.grades = {}

    def add_course(self, course_code):
        if course_code not in self.courses:
            self.courses.append(course_code)

    def add_grade(self, course_code, grade):
        self.grades[course_code] = grade

    def calculate_average(self):
        if not self.grades:
            return 0
        return sum(self.grades.values()) / len(self.grades)

    def display_info(self):
        return (
            f"ID: {self.student_id}\n"
            f"{super().display_info()}\n"
            f"Courses: {', '.join(self.courses) if self.courses else 'None'}\n"
            f"Average: {self.calculate_average():.2f}"
        )

    def to_dict(self):
        return {
            "student_id": self.student_id,
            "name": self._name,
            "age": self._age,
            "courses": self.courses,
            "grades": self.grades
        }