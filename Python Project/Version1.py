# =========================
# Imports
# =========================
from characters import (
    player,
    david,
    excel,
    anita,
    april,
    brox,
    tony,
    big_mike,
    emma,
    somzy,
    guard1
)

# =========================================================
# OOP PRINCIPLES USED
# =========================================================
# 1. ENCAPSULATION
#    -> All game logic is stored inside classes.
# 2. INHERITANCE
#    -> characters.py can contain:
#       Character
#          ├── Student
#          └── Staff
#    All characters inherit common behavior.
# 3. POLYMORPHISM
#    -> All character objects use the same speak() method.
# 4. ABSTRACTION
#    -> The Game class hides complex story logic from main.

# =========================================================
# SCENE CLASS
# =========================================================
class Scene:
    def __init__(self, title, background):
        self.title = title
        self.background = background

    def show(self):
        print("\n" + "=" * 60)
        print(self.title)
        print(f"BACKGROUND: {self.background}")
        print("=" * 60)

# =========================================================
# GAME CLASS
# =========================================================
class Game:
    def __init__(self):
        # STORY FLAGS
        self.trusted_david = False
        self.refused_david = False
        self.trusted_brox = False

    # =====================================================
    # UTILITY METHODS
    # =====================================================
    def pause(self):
        input("\n(Press Enter to continue)\n")

    def choice(self, options):
        for key, value in options.items():
            print(f"{key}. {value}")

        while True:
            answer = input("\nChoose: ").upper()
            if answer in options:
                return answer
            print("Invalid choice.")

    # =====================================================
    # OPENING
    # =====================================================
    def opening(self):
        scene = Scene("OPENING", "Background 0")
        scene.show()

        print("\nYour phone vibrates...\n")
        print('"DON\'T TRUST DAVID"')

        self.pause()

    # =====================================================
    # HOSTEL SCENE
    # =====================================================
    def hostel_scene(self):
        scene = Scene("SCENE 1 - HOSTEL", "Background 1")
        scene.show()

        david.speak("I'm not feeling too well. Could you follow me to the school clinic?")

        print("\nCHOICE 1\n")
        options = {
            "A": "Sure, let me get dressed.",
            "B": "No dude, get lost.",
            "C": "Sorry, I'm really tired."
        }
        answer = self.choice(options)

        # =========================================
        # OPTION A
        # =========================================
        if answer == "A":
            self.trusted_david = True

            player.speak("Sure, let me get dressed.")

            david.speak("Thanks. I owe you one.")

        # =========================================
        # OPTION B
        # =========================================
        elif answer == "B":

            self.refused_david = True

            player.speak("No dude, get lost.")

            david.speak("Please. I wouldn't ask if it wasn't serious.")

            player.speak("Can't Tony take you?")

            david.speak("I trust you more.")

            print("\n...")

            player.speak("Fine.")

        # =========================================
        # OPTION C
        # =========================================
        elif answer == "C":

            self.refused_david = True

            player.speak("Sorry. I'm exhausted.")

            david.speak("It'll only take five minutes.")

            player.speak("You sure you're okay?")

            david.speak("No. That's the problem.")

            print("\n...")

            player.speak("Alright. Let's go.")

        self.pause()

        self.clinic_scene()

    # =====================================================
    # CLINIC SCENE
    # =====================================================
    def clinic_scene(self):
        # SCENE 2
        scene = Scene("SCENE 2 - CLINIC", "Background 2")
        scene.show()

        david.speak("Wait here for me, alright? This won't take long.")

        if self.refused_david:
            david.speak("And thanks... for coming anyway.")

        self.pause()

        # SCENE 3
        scene = Scene("SCENE 3 - TIME PASSING", "Graphics 2")
        scene.show()

        print("\nTime passes...\n")

        self.pause()

        # SCENE 4
        scene = Scene("SCENE 4 - OUTSIDE CLINIC", "Background 2")
        scene.show()

        guard1.speak("Hey! What are you doing out here by this time?")

        player.speak("My friend David just went in.")

        guard1.speak("I'll escort him back. You just go on ahead.")

        player.speak("Alright.")

        self.pause()

        self.hostel_morning()

    # =====================================================
    # HOSTEL MORNING
    # =====================================================
    def hostel_morning(self):
        scene = Scene("SCENE 5 - HOSTEL", "Background 1")
        scene.show()

        tony.speak("Where's David? He never came back last night.")

        player.speak("I don't know.")

        tony.speak("You went out with him. Where did you go?")

        player.speak("The clinic.")

        print("\nYou notice everyone suddenly looking at you differently.")

        self.pause()

        self.classroom_scene()

    # =====================================================
    # CLASSROOM SCENE
    # =====================================================
    def classroom_scene(self):
        scene = Scene("SCENE 6 - CLASSROOM", "Background 3")
        scene.show()

        print("\nEveryone gives you suspicious glances.\n")

        april.speak("Where's David?! Weren't you with him?")

        player.speak("We went to the clinic. That's all.")

        april.speak("Find him or there'll be hell to pay.")

        print()

        anita.speak("Are you lying about where you two went?")

        player.speak("No. I walked him to the clinic.")

        anita.speak("I checked the records. Nobody was attended to after 10pm.")

        player.speak("That doesn't make sense.")

        player.speak("I walked him there myself. He said he wasn't feeling well")

        anita.speak("Maybe he lied?")

        # SMALL FLAG DIFFERENCE
        if self.trusted_david:
            player.speak("No. David wouldn't lie to me.")

        else:
            player.speak("...I don't know anymore.")

        print()

        brox.speak("I'm not so sure about that.")

        player.speak("What's that supposed to mean?")

        brox.speak("David wasn't exactly innocent.")

        print("\nCHOICE 2\n")
        options = {
            "A": "Trust Brox",
            "B": "Believe David"
        }

        answer = self.choice(options)
        if answer == "A":
            self.trusted_brox = True
            self.brox_truth_scene()
        else:
            self.trusted_brox = False
            self.brox_hidden_scene()
    # =====================================================
    # TRUST BROX
    # =====================================================
    def brox_truth_scene(self):
        scene = Scene("SCENE 7 - CLASSROOM", "Background 3")
        scene.show()

        player.speak("What do you mean?")

        brox.speak("David was cheating on April.")

        player.speak("With who?")

        brox.speak("With me.")

        brox.speak("Someone found out and started blackmailing him.")

        brox.speak("Sending disappearing texts.")

        brox.speak("I'm the only person he told where they were meeting.")

        player.speak("Where?")

        brox.speak("Behind the clinic.")

        player.speak("That explains everything.")

        player.speak("I need to tell the principal.")

        self.pause()

        self.excel_scene()

    # =====================================================
    # DON'T TRUST BROX
    # =====================================================
    def brox_hidden_scene(self):
        scene = Scene("SCENE 7B - CLASSROOM", "Background 3")
        scene.show()

        player.speak("Why are you acting like you know him?")

        brox.speak("Ugh... never mind.")

        self.pause()

        self.excel_scene()

    # =====================================================
    # EXCEL SCENE
    # =====================================================
    def excel_scene(self):
        scene = Scene("SCENE 8 - CLASSROOM", "Background 3")
        scene.show()

        excel.speak("Hey dude.")

        player.speak("Seriously? This isn't the time.")

        excel.speak("I'm sure he isn't gone gone.")

        player.speak("Then where is he?")

        excel.speak("He probably hurt himself.")

        player.speak("How?")

        excel.speak("I don't know. Behind the clinic is muddy.")

        excel.speak("Maybe he slipped.")

        print("\n...")

        player.speak("Yeah... maybe.")

        self.pause()

        self.accusation_scene()

    # =====================================================
    # ACCUSATION SCENE
    # =====================================================
    def accusation_scene(self):
        scene = Scene("SCENE 9 - ACCUSATION", "Selection Box")
        scene.show()

        print("\nWho hurt David?\n")
        options = {
            "A": "Excel",
            "B": "April",
            "C": "David",
            "D": "Brox"
        }
        answer = self.choice(options)

        # =========================================
        # EXCEL
        # =========================================
        if answer == "A":
            player.speak("You did this, Excel!")

            player.speak("Nobody said David went behind the clinic.")

            player.speak("How did you know?")

            excel.speak("I...")

            excel.speak("You're right.")

            excel.speak("I blackmailed him.")

            excel.speak("I couldn't stand seeing Brox treated like a side piece.")

            print("\nExcel gets arrested.")

            self.prison_scene("Excel")

        # =========================================
        # APRIL
        # =========================================
        elif answer == "B":
            player.speak("You found out David was cheating.")

            player.speak("So you made him pay.")

            april.speak("Are you insane?")

            april.speak("Who would cheat on all this?")

            print("\nYou get arrested.")

            self.prison_scene("Player")

        # =========================================
        # DAVID
        # =========================================
        elif answer == "C":
            player.speak("Nobody hurt him.")

            player.speak("David disappeared himself.")

            april.speak("Be serious.")

            april.speak("We all know it was you.")

            print("\nYOU get arrested.")

            self.prison_scene("Player")

        # =========================================
        # BROX
        # =========================================
        elif answer == "D":
            if self.trusted_brox:
                player.speak("You were tired of being the side piece.")

                brox.speak("I thought you trusted me.")
            else:
                player.speak("You're obviously hiding something.")

                brox.speak("I'm starting to suspect you did all this.")

            print("\nYOU get arrested.")

            self.prison_scene("Player")

    # =====================================================
    # PRISON SCENE
    # =====================================================
    def prison_scene(self, arrested_person):
        scene = Scene("SCENE 10 - PRISON", "Background 4")
        scene.show()

        print(f"\n{arrested_person} is behind bars.\n")

        emma.speak("You'll need friends if you plan to survive around here.")

        somzy.speak("Don't worry. We'll take good care of you.")

        big_mike.speak("Just don't clench.")
        print("\n========== END ==========")

    # =====================================================
    # START GAME
    # =====================================================
    def start(self):
        self.opening()
        self.hostel_scene()

# =========================================================
# START GAME
# =========================================================
game = Game()
game.start()