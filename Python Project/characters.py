class Character():
    def __init__(self, name, role):
        self.name = name
        self.role = role
    
    def speak(self, message):
        print(self.name + ": "+ message)

class Student(Character):
    pass

class Staff(Character):
    pass

player = Student("Player", "Detective")  
david = Student("David", "Victim")
excel = Student("Excel", "Villain") 
anita = Student("Anita", "Health Prefect")
april = Student("April", "David's GF")
brox = Student("Brox", "Side-piece")
tony = Staff("Tony", "Hostel Supervisor")
big_mike = Character("Big Mike", "Inmate")
emma = Character("Emma", "Inmate")
somzy = Character("Somzy", "Inmate") 
guard1 = Staff("Guard1", "Security Guard")    