"""
Group Members:
Omietimi Mikel- 242030032
Abah Michael- 242030027
Esa Emmanuel- 242030088
Egwuonwu Abumchukwu- 242030003
Uwadiale Osekalome- 242030075
"""

import os
import tkinter as tk
from PIL import Image, ImageTk
from characters import (player, david, excel, anita, april, brox, tony, big_mike, emma, somzy, guard1)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class Scene:
    def __init__(self, root, background_path, characters=None, next_scene=None, dialogue=False):
        for widget in root.winfo_children():
            widget.destroy()
        self.canvas = tk.Canvas(root, width=1280, height=720)
        self.canvas.pack()

        image = Image.open(os.path.join(BASE_DIR, background_path)).convert("RGBA")
        image = image.resize((1280, 720))
        self.photo = ImageTk.PhotoImage(image)
        self.canvas.create_image(0, 0, anchor="nw", image=self.photo)
        
        self.char_images = []
        if characters:
            for char in characters:
                img = Image.open(os.path.join(BASE_DIR, char["path"])).convert("RGBA")
                img = img.resize(char.get("size", (300, 500)))
                photo = ImageTk.PhotoImage(img)
                self.char_images.append(photo)
                self.canvas.create_image(int(char.get("x", 0)), int(char.get("y", 0)), anchor="nw", image=photo)
        if dialogue:
            self.canvas.create_rectangle(50, 30, 1230, 180, fill="black")
            self.dialogue_text = self.canvas.create_text(70, 50, anchor="nw", text="", fill="white",font=("Arial", 20),width=1100)
        
        if next_scene:
            root.bind("<Return>", lambda event: next_scene())
root = tk.Tk()

class Game:
    def __init__(self):
        self.trusted_david = False
        self.refused_david = False
        self.trusted_brox = False
        self.has_choice = False
        self.mode = "dialogue"
        self.dialogues = []
        self.dialogue_index = 0
        self.choice_actions = {}
    def next_dialogue(self, event=None):
        if self.mode == "choice":
            return
        if self.dialogue_index < len(self.dialogues):
            line = self.dialogues[self.dialogue_index]
            if self.text_mode == "conversation":
                current_text = self.scene.canvas.itemcget(self.scene.dialogue_text, "text")
                new_text = current_text + ("\n" if current_text else "") + line
                self.scene.canvas.itemconfig(self.scene.dialogue_text, text=new_text)
            else:
                self.scene.canvas.itemconfig(self.scene.dialogue_text, text=line)
            self.dialogue_index += 1
            if (self.dialogue_index == len(self.dialogues) and self.waiting_for_choice):
                root.unbind("<Return>")
                root.bind("<Key>", self.choice_input)    
        else:
            if self.waiting_for_choice:
                self.waiting_for_choice = False
                root.bind("<Key>", self.choice_input)
            else:      
                if self.next_scene:
                    self.next_scene()
                else:
                    root.destroy()       
    def setup_choice(self, actions):
        self.choice_actions = actions         
    def choice_input(self, event):
        key = event.char.lower()
        if key in self.choice_actions:
            self.choice_actions[key]()  
    def choice1_a(self):
            root.unbind("<Key>")
            self.trusted_david = True
            self.clinic_scene()
            self.next_dialogue()
    def choice1_b(self):
            root.unbind("<Key>")
            self.refused_david = True
            self.david_beg_scene()
            self.next_dialogue()
    def choice1_c(self):
            root.unbind("<Key>")
            self.refused_david = True
            self.david_beg_scene() 
            self.next_dialogue()          
    def choice2_a(self):
        root.unbind("<Key>")
        self.trusted_brox = True
        self.brox_truth_scene1()
        self.next_dialogue()
    def choice2_b(self):
        root.unbind("<Key>")
        self.brox_hidden_scene()
        self.next_dialogue()            
    def choice3_a(self):
        root.unbind("<Key>")
        self.accusationexcel()
        self.next_dialogue()
    def choice3_b(self):
        root.unbind("<Key>")
        self.accusationapril()
        self.next_dialogue()
    def choice3_c(self):
        root.unbind("<Key>")
        if self.trusted_brox:
            self.accusationbroxA()
        else:
            self.accusationbroxB()
        self.next_dialogue()                      
    def opening(self):
        self.scene = Scene(root, r"images\Backgrounds\opening_image.png", next_scene = self.hostelscene1)    
    def hostelscene1(self):
        self.scene = Scene(root, r"images\Backgrounds\hostel.png", characters=[{"path": "images/Characters/Player.png", "x": 100, "y": 200, "size": (300, 500)}],dialogue=True)     
        self.text_mode = "narration"
        self.dialogues = ["You wake up feeling strange.", "Your phone vibrates.", "A Mysterious Message appears."]
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.unknown_message
        root.bind("<Return>", self.next_dialogue)
    def unknown_message(self):
        self.scene = Scene(root, r"images\Backgrounds\unknown_message.jpeg", next_scene= self.unknown_message_deleted)
    def unknown_message_deleted(self):
        self.scene = Scene(root, r"images\Backgrounds\unknown_message_deleted.jpeg", next_scene = self.hostelscene2)
    def hostelscene2(self):
        self.scene = Scene(root, r"images\Backgrounds\hostel.png", next_scene= self.hostelscene3, dialogue=True)
        self.text_mode = "narration"
        self.dialogues = ["David Enters"]
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.hostelscene3
        root.bind("<Return>", self.next_dialogue)
    def hostelscene3(self):      
        root.unbind("<Return>")
        root.unbind("<Key>")
        self.has_choice = True
        self.scene = Scene(root, r"images\Backgrounds\hostel.png", characters=[{"path": "images/Characters/David.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Player.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.clinic_scene, dialogue=True)    
        self.text_mode ="conversation"
        self.dialogues = ["David: I'm not feeling too well. Could you follow me to the school clinic?", "A: Sure, let's go.\nB: No dude, get lost.\nC: Sorry, I'm really tired."]
        self.dialogue_index = 0 
        self.waiting_for_choice = True
        self.setup_choice({"a": self.choice1_a, "b": self.choice1_b, "c": self.choice1_c})
        root.bind("<Return>", self.next_dialogue)
    def david_beg_scene(self):
        root.unbind("<Return>")
        root.unbind("<Key>")
        self.scene = Scene(root, r"images\Backgrounds\hostel.png", characters=[{"path": "images/Characters/David.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Player.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.clinic_scene, dialogue=True)    
        self.text_mode ="conversation"
        self.dialogues = ["David: Please. I wouldn't ask if it wasn't serious.", "Player: Can't Tony take you?", "David: I trust you more.", "Player:.....Fine."]
        self.dialogue_index = 0 
        self.waiting_for_choice = False 
        self.next_scene = self.clinic_scene
        root.bind("<Return>", self.next_dialogue)    
    def clinic_scene(self):
        root.unbind("<Return>")
        root.unbind("<Key>")
        self.scene = Scene(root, r"images\Backgrounds\clinic_night.png", characters=[{"path": "images/Characters/David.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Player.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.clinic_scene2, dialogue=True)
        self.text_mode ="conversation"
        self.dialogues = ["David: Wait here for me, alright? This won't take long.", "Player: Alright"]
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.clinic_scene2
        root.bind("<Return>", self.next_dialogue)
    def clinic_scene2(self):
        root.unbind("<Return>")
        root.unbind("<Key>")
        self.scene = Scene(root, r"images\Backgrounds\clinic_night.png", characters=[{"path": "images/Characters/Player.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.clinic_scene3, dialogue=True)
        self.text_mode = "narration"
        self.dialogues = ["Time Passes...", "A Security Guard Approaches"]
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.clinic_scene3
        root.bind("<Return>", self.next_dialogue)
    def clinic_scene3(self):
        root.unbind("<Return>")
        root.unbind("<Key>")
        self.scene = Scene(root, r"images\Backgrounds\clinic_night.png", characters=[{"path": "images/Characters/Player.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Guard1.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.hostelscene4, dialogue=True)
        self.text_mode = "conversation"
        self.dialogues = ["Guard1: Hey! What are you doing out here by this time?", "Player: My friend, David, just went in.", "Guard1: I'll escort him back. You just go on ahead.", "Player: Alright."]  
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.hostelscene4
        root.bind("<Return>", self.next_dialogue)
    def hostelscene4(self):
        root.unbind("<Return>")
        root.unbind("<Key>")
        self.scene = Scene(root, r"images\Backgrounds\hostel.png", characters=[{"path": "images/Characters/Tony.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Player.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.hostelscene5, dialogue=True)        
        self.text_mode = "conversation"
        self.dialogues = ["Tony: Wake Up!", "Player: What's Going on?", "Tony: Where's David? You went out together; he never came back.", "Player: I don't know."]
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.hostelscene5
        root.bind("<Return>", self.next_dialogue)
    def hostelscene5(self):
        root.unbind("<Return>")
        root.unbind("<Key>")
        self.scene = Scene(root, r"images\Backgrounds\hostel.png", characters=[{"path": "images/Characters/Player.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.classroomscene1, dialogue=True)        
        self.text_mode = "conversation"
        self.dialogues = ["You notice you're under suspicion."]
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.classroomscene1
        root.bind("<Return>", self.next_dialogue)
    def classroomscene1(self):
        root.unbind("<Return>")
        root.unbind("<Key>")
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/Player.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.classroomscene2, dialogue=True)
        self.text_mode = "narration"
        self.dialogues = ["You walk into class.", "You notice people giving you suspicious glances.", "David's girlfriend, April, approaches."]
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.classroomscene2
        root.bind("<Return>", self.next_dialogue)
    def classroomscene2(self):
        root.unbind("<Return>")
        root.unbind("<Key>")
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/Player.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/April.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.classroomscene3, dialogue=True)
        self.text_mode = "conversation"
        self.dialogues = ["April: Where's David?! Weren't you with him?", "Player: We went to the clinic. That's all.", "April: Find him or there'll be hell to pay."]
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.classroomscene3
        root.bind("<Return>", self.next_dialogue)
    def classroomscene3(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/Player.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.classroomscene4, dialogue=True)
        self.text_mode = "narration"
        self.dialogues = ["April leaves.", "Anita Approaches..."]
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.classroomscene4
        root.bind("<Return>", self.next_dialogue)    
    def classroomscene4(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/Player.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Anita.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.classroomscene5, dialogue=True)
        self.text_mode = "conversation"
        self.dialogues = ["Anita: Were you lying about where you two really went?", "Player: No. I walked him to the clinic.", "Anita: I checked the records. Nobody was attended to after 10pm.", "Player: That doesn't make sense."]    
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.classroomscene5
        root.bind("<Return>", self.next_dialogue) 
    def classroomscene5(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/Player.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Anita.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.classroomscene6, dialogue=True)
        self.text_mode = "conversation"
        self.dialogues = ["Player: He said he wasn't feeling well.","Anita: Maybe he lied?", "Player: No. He wouldn't lie to me.", "Brox: I'm not so sure about that." ]    
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.classroomscene6
        root.bind("<Return>", self.next_dialogue) 
    def classroomscene6(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/Player.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Brox.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.brox_truth_scene1, dialogue=True)
        self.text_mode = "conversation"
        self.dialogues = ["Player: What's that supposed to mean?","Brox: Look, David wasn't exactly innocent. Trust Me.", "A. Trust Brox\nB. Believe David"]    
        self.dialogue_index = 0
        self.waiting_for_choice = True
        self.setup_choice({"a": self.choice2_a, "b": self.choice2_b})
        root.bind("<Return>", self.next_dialogue)
    def brox_truth_scene1(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/Player.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Brox.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.brox_truth_scene2, dialogue=True)
        self.text_mode = "conversation"
        self.dialogues = ["Player: What do you mean?","Brox: David was cheating on April.", "Player: With who?", "Brox: With me."]    
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.brox_truth_scene2
        root.bind("<Return>", self.next_dialogue)
    def brox_truth_scene2(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/Player.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Brox.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.brox_truth_scene3, dialogue=True)
        self.text_mode = "conversation"
        self.dialogues = ["Brox: Someone found out and started blackmailing him, sending disappearing texts.","Brox: I'm the only person he told where they were meeting.", "Player: Where?", "Brox: Behind the clinic."]    
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.brox_truth_scene3   
        root.bind("<Return>", self.next_dialogue)
    def brox_truth_scene3(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/Player.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Brox.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.classroomscene7, dialogue=True)
        self.text_mode = "conversation"
        self.dialogues = ["Player: That explains everything.", "Player: I need to tell the principal."]    
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.classroomscene7    
        root.bind("<Return>", self.next_dialogue)    
    def brox_hidden_scene(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/Player.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Brox.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.classroomscene7, dialogue=True)
        self.text_mode = "conversation"
        self.dialogues = ["Player: Why are you acting like you know him?", "Brox: Ugh... never mind."]    
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.classroomscene7
        root.bind("<Return>", self.next_dialogue)
    def classroomscene7(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/Player.png", "x": 800, "y": 200, "size": (300, 500)}], next_scene = self.classroomscene8, dialogue=True)
        self.text_mode = "narration"
        self.dialogues = ["You walk towards the door.", "Excel approaches."]    
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.classroomscene8
        root.bind("<Return>", self.next_dialogue)
    def classroomscene8(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/Player.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Excel.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.classroomscene9, dialogue=True)
        self.text_mode = "conversation"
        self.dialogues = ["Excel: Hey dude.", "Player: Seriously? This isn't the time.", "Excel: Chill. I'm sure he isn't gone gone.", "Player: Then where is he?"]    
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.classroomscene9
        root.bind("<Return>", self.next_dialogue)
    def classroomscene9(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/Player.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Excel.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.accusationscene, dialogue=True)
        self.text_mode = "conversation"
        self.dialogues = ["Excel: He must've gotten hurt.", "Player: How?", "Excel: Behind the clinic is muddy. Maybe he slipped.", "Player: Yeah...maybe."]    
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.accusationscene
        root.bind("<Return>", self.next_dialogue)
    def accusationscene(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/Brox.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Excel.png", "x": 100, "y": 200, "size": (300, 500)}, {"path": "images/Characters/April.png", "x": 450, "y": 200, "size": (300, 500)}], next_scene = self.accusationexcel, dialogue=True)
        self.text_mode = "conversation"
        self.dialogues = ["Who hurt David?\nA. Excel\nB. April\nC. Brox"]    
        self.dialogue_index = 0
        self.waiting_for_choice = True
        self.setup_choice({"a": self.choice3_a, "b": self.choice3_b, "c": self.choice3_c})
        root.bind("<Return>", self.next_dialogue)
    def accusationexcel(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/Excel.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Player.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.excel_gets_arrested1, dialogue=True)
        self.text_mode = "conversation"
        self.dialogues = ["Player: You did this, Excel! Nobody said David went behind the clinic. How did you know?", "Excel: I...I...You're right. I blackmailed him.", "Excel: I couldn't stand seeing Brox treated like a side piece."]    
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.excel_gets_arrested1 
        root.bind("<Return>", self.next_dialogue)
    def accusationapril(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/April.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Player.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.you_get_arrested1, dialogue=True)
        self.text_mode = "conversation"
        self.dialogues = ["Player: You did this, April! You found out David was cheating. So you made him pay.","April: Are you insane?", "April: Who would cheat on all this?"]    
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.you_get_arrested1
        root.bind("<Return>", self.next_dialogue)
    def accusationbroxA(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/Brox.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Player.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.you_get_arrested1, dialogue=True)
        self.text_mode = "conversation"
        self.dialogues = ["Player: You did this, Brox! You were tired of being the side piece.", "Brox: I thought you trusted me."]    
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.you_get_arrested1  
        root.bind("<Return>", self.next_dialogue)
    def accusationbroxB(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/Brox.png", "x": 800, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Player.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.you_get_arrested1, dialogue=True)
        self.text_mode = "conversation"
        self.dialogues = ["Player: You did this, Brox! You're obviously hiding something.", "Brox: I'm starting to suspect you did all this."]    
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.you_get_arrested1 
        root.bind("<Return>", self.next_dialogue) 
    def you_get_arrested1(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/Player.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.you_get_arrested2, dialogue=True)
        self.text_mode = "narration"
        self.dialogues = ["You were Wrong.", "You get arrested..."]    
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.you_get_arrested2   
        root.bind("<Return>", self.next_dialogue)     
    def you_get_arrested2(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\prison.png", characters=[{"path": "images/Characters/PlayerArrested.png", "x": 300, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Big_Mike.png", "x": 100, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Emma.png", "x": 500, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Somzy.png", "x": 800, "y": 200, "size": (300, 500)}], next_scene = None, dialogue=True)
        self.text_mode = "conversation"
        self.dialogues = ["Inmate Emma: You'll need friends if you plan to survive around here.", "Inmate Somzy: Don't worry. We'll take good care of you.", "Inmate Big_mike: Just don't clench."]    
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = None    
        root.bind("<Return>", self.next_dialogue)
    def excel_gets_arrested1(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\classroom.png", characters=[{"path": "images/Characters/Player.png", "x": 100, "y": 200, "size": (300, 500)}], next_scene = self.excel_gets_arrested2, dialogue=True)
        self.text_mode = "narration"
        self.dialogues = ["You were right.", "Excel gets arrested..."]    
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = self.excel_gets_arrested2
        root.bind("<Return>", self.next_dialogue)    
    def excel_gets_arrested2(self):
        root.unbind("<Return>")
        root.unbind("<Key>")    
        self.scene = Scene(root, r"images\Backgrounds\prison.png", characters=[{"path": "images/Characters/ExcelArrested.png", "x": 300, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Big_Mike.png", "x": 100, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Emma.png", "x": 500, "y": 200, "size": (300, 500)}, {"path": "images/Characters/Somzy.png", "x": 800, "y": 200, "size": (300, 500)}], next_scene = None, dialogue=True)
        self.text_mode = "conversation"
        self.dialogues = ["Inmate Emma: You'll need friends if you plan to survive around here.", "Inmate Somzy: Don't worry. We'll take good care of you.", "Inmate Big_mike: Just don't drop the soap."]    
        self.dialogue_index = 0
        self.waiting_for_choice = False
        self.next_scene = None
        root.bind("<Return>", self.next_dialogue)             
    def start(self):
        self.opening()
        root.mainloop()
        
game = Game()
game.start()