import customtkinter as ctk
from PIL import Image
import pywinstyles
import json
import os
import face_data
import threading
import facerec
from pathlib import Path
root = ctk.CTk()
root.title('PROJECT')
root.geometry('900x600')

root.resizable(False, False)

mainframe  = ctk.CTkFrame(root, height= 600, width = 900)
mainframe.place(x=0, y= 0)


edppage = ctk.CTkFrame(mainframe, corner_radius= 0)
welcomepage = ctk.CTkFrame(mainframe, corner_radius= 0)
ldppage = ctk.CTkFrame(mainframe, corner_radius= 0, fg_color="#494D4D", width= 900, height = 600)
scnpage = ctk.CTkFrame(mainframe, corner_radius= 0, fg_color="#494D4D", width= 900, height = 600)

pages =[welcomepage,ldppage,scnpage,edppage]
count = 0

temp = ["16°C","17°C", "18 °C", "19°C", "20°C", "21°C", "22°C", "23°C", "24°C", "25°C", "26°C", "27°C", "28°C", "29°C", "30°C",  ]
selectedoption = ctk.StringVar(value="16°C")

huelist = ["Red","Orange", "Yellow", "Green", "Blue", "Indigo", "Violet" ]
selectedoptionh = ctk.StringVar(value="Red")

BASE_DIR = Path(__file__).parent

print(BASE_DIR)



#mainpagestuff
hotelroom = ctk.CTkImage(dark_image=Image.open(BASE_DIR / "Untitled design (3).png"),size=(900, 600))
picbackground = ctk.CTkLabel(welcomepage, text ="", image = hotelroom,)
picbackground.pack(side =ctk.LEFT, fill = ctk.BOTH, expand = True, padx = 0, pady = 0)

profilescanbutton = ctk.CTkButton(picbackground, text = 'LOAD PROFILE', font = ('Perpetua Titling MT', 20, "bold") ,hover_color = "#3D187D", text_color = 'white', corner_radius = 15 , bg_color = '#000001', fg_color = '#000001', height= 30, width = 200, border_color='white', border_width= 2, command= lambda: showpage(1) )
profilescanbutton.place(x = 533.3333, y = 534 )
profilenewbutton = ctk.CTkButton(picbackground, text = 'NEW PROFILE', font = ('Perpetua Titling MT', 20, "bold"), hover_color = "#943083", text_color = 'white',   corner_radius = 15, fg_color = '#000001',height= 30, width = 200, bg_color = '#000001',border_color='white', border_width= 2, command= lambda: showpage(2) )
profilenewbutton.place(x = 166.666667, y = 534 ) 
welcomepagelabel = ctk.CTkLabel(picbackground, corner_radius = 0, text = 'WELCOME TO YOUR SUITE ', font = ('Felix Titling', 40, 'bold',), fg_color ='#000001', justify = 'center',)
welcomepagelabel.place(relx = 0.5, rely = 0.13, anchor ='center')
extralabel = ctk.CTkLabel(picbackground, corner_radius = 15, text = 'Select an option below to continue. Choose Load Profile to access an existing profile, New Profile to perform a fresh facial scan and create a new profile', wraplength= 210, font = ('Poor Richard', 30, ), fg_color ='#000001', bg_color ='#000001', justify = 'center', text_color= "#F5F5F5")
extralabel.place(relx = 0.1985, rely=0.55,anchor ='center')

#loadpagestuf
textload = ctk.CTkLabel(ldppage, corner_radius=0, text='PROFILE SELECTION', font=('Felix Titling', 40, 'bold'),bg_color = '#000001', fg_color = '#000001', justify='center')
textload.place(relx=0.5, rely=0.13, anchor='center')

backload = ctk.CTkButton(ldppage, text='BACK', font=('Poor Richard', 25, "bold"), hover_color='red', text_color='white', corner_radius=15, height=20, width=120, fg_color='#000001', bg_color='#000001', border_color='white', border_width=2, command=lambda: showpage(0))
backload.place(rely=0.06, relx=0.10, anchor='center')

loadinfo = ctk.CTkLabel(ldppage, corner_radius=15, text='Please click the Scan Now button to scan your face and load your profile.', wraplength=650, font=('Poor Richard', 25), fg_color='#000001', bg_color='#000001', justify='center', text_color="#F5F5F5")
loadinfo.place(relx=0.5, rely=0.25, anchor='center')

loadnamelabel = ctk.CTkLabel(ldppage, width=100, height=25, text='NAME:', text_color='White', font=('Felix Titling', 20))
loadnamelabel.place(relx=0.1, rely=0.4, anchor='center')

loadname = ctk.CTkLabel(ldppage, width=400, height=25, text='', text_color='White', font=('Lucida Fax', 20))
loadname.place(relx=0.4, rely=0.4, anchor='center')

loadtemplabel = ctk.CTkLabel(ldppage, width=100, height=25, text='TEMP:', text_color='White', font=('Felix Titling', 20))
loadtemplabel.place(relx=0.1, rely=0.5, anchor='center')

loadtemp = ctk.CTkLabel(ldppage, width=400, height=25, text='', text_color='White', font=('Lucida Fax', 20))
loadtemp.place(relx=0.4, rely=0.5, anchor='center')

loadhuelabel = ctk.CTkLabel(ldppage, width=100, height=25, text='HUE:', text_color='White', font=('Felix Titling', 20))
loadhuelabel.place(relx=0.1, rely=0.6, anchor='center')

loadhue = ctk.CTkLabel(ldppage, width=400, height=25, text='', text_color='White', font=('Lucida Fax', 20))
loadhue.place(relx=0.4, rely=0.6, anchor='center')

def run_recognition_worker():
    username = facerec.recognizeface()
    if username is None:
        print("Face not recognized")
        return

    data = loaddata(username)
    if data:
        loadname.configure(text=data["name"])
        loadtemp.configure(text=data["temperature"])
        loadhue.configure(text=data["hue"])


def loadprof():
    threading.Thread(target=run_recognition_worker, daemon=True).start()
    

profileloadbutton = ctk.CTkButton(ldppage,text = "Scan Now", command = loadprof, font = ('Felix Titling', 20), border_color= 'white', border_width= 1, hover_color= "#4747D8", fg_color='white', text_color='black')
profileloadbutton.place( relx = 0.8, rely = 0.9, anchor ='center')


# newpagestuff
textnew = ctk.CTkLabel(scnpage, corner_radius=0, text='PROFILE REGISTRATION', font=('Felix Titling', 40, 'bold'), fg_color='#000001', justify='center')
textnew.place(relx=0.5, rely=0.13, anchor='center')
bbutton = ctk.CTkButton(scnpage, text='BACK', font=('Poor Richard', 25, "bold"), hover_color='red', text_color='white', corner_radius=15, height=20, width=120, fg_color='#000001', bg_color='#000001', border_color='white', border_width=2, command=lambda: showpage(0))
bbutton.place(rely=0.06, relx=0.10, anchor='center')
extralabelnew = ctk.CTkLabel(scnpage, corner_radius = 15, text = 'Please fill in your details and adjust the options to your preference then click the Scan Now button to save your profile and initiate the scan ', wraplength= 650, font = ('Poor Richard', 25, ), fg_color ='#000001', bg_color ='#000001', justify = 'center', text_color= "#F5F5F5")
extralabelnew.place(relx = 0.5, rely=0.25,anchor ='center')
Name = ctk.CTkTextbox(scnpage, width = 400, height = 25, corner_radius= 0, text_color= 'White', font = ('Lucida Fox', 20))
Name.place( relx = 0.4, rely = 0.4, anchor ='center')
Namelabel = ctk.CTkLabel(scnpage, width = 100, height = 25, corner_radius= 0, text_color= 'White', font = ('Felix Titling', 20), justify ='center', text='NAME:')
Namelabel.place( relx = 0.1, rely = 0.4, anchor ='center')

Temp = ctk.CTkComboBox(scnpage,width = 100, height = 25, values = temp, corner_radius= 0, text_color= 'White', font = ('Lucida Fox', 20), justify ='center', state ='readonly', variable = selectedoption)
Temp.place( relx = 0.4, rely = 0.5,relwidth = 0.44444 ,anchor ='center')

TEMP = ctk.CTkLabel(scnpage, width = 100, height = 25, corner_radius= 0, text_color= 'White', font = ('Felix Titling', 20), justify ='center', text='TEMP:')
TEMP.place( relx = 0.1, rely = 0.5, anchor ='center')

hue = ctk.CTkComboBox(scnpage,width = 100, height = 25, values = huelist, corner_radius= 0, text_color= 'White', font = ('Lucida Fox', 20), justify ='center', state ='readonly',variable = selectedoptionh)
hue.place( relx = 0.4, rely = 0.6,relwidth = 0.44444 ,anchor ='center')

Hue= ctk.CTkLabel(scnpage, width = 100, height = 25, corner_radius= 0, text_color= 'White', font = ('Felix Titling', 20), justify ='center', text='HUE:')
Hue.place( relx = 0.1, rely = 0.6, anchor ='center')



def preftemphue():
    selction = selectedoption.get()
    selctionh = selectedoptionh.get()
    return selction, selctionh
   
def savedata():
    username = getn().strip()
    if username =="":
        print("Enter a Name")
        return
    data = {"name": username, "temperature": selectedoption.get(), "hue": selectedoptionh.get()}
    filepath = os.path.join(profiledir, f"{username}.json")

    with open(filepath, "w") as f:
        json.dump(data,f,)
    print("Profile Saved")
    
    threading.Thread(target=face_data.getfacedata, args = (username,)).start()

def getn():
    return Name.get ("1.0", "end-1c")



def loaddata(username):
    filepath = os.path.join(profiledir,f"{username}.json")
    if not os.path.exists(filepath):
        return None
    with open (filepath,"r") as f:
        return json.load(f)

save = ctk.CTkButton(scnpage, text = "Scan Now", command = savedata, font = ('Felix Titling', 20), border_color= 'white', border_width= 1, hover_color= "#4747D8", fg_color='white', text_color='black')
save.place( relx = 0.8, rely = 0.9, anchor ='center')


#edit
#textedp = ctk.CTkLabel(edppage, text='hmmm', font=('Arial', 20))
#text edp. place(x=200, y=50)

pywinstyles.set_opacity(welcomepagelabel, color = '#000001')
pywinstyles.set_opacity(extralabel, color = '#000001')
pywinstyles.set_opacity(profilescanbutton, color = '#000001')
pywinstyles.set_opacity(profilenewbutton, color = '#000001')
pywinstyles.set_opacity(bbutton, color = '#000001')
pywinstyles.set_opacity(textnew, color='#000001')
pywinstyles.set_opacity(extralabelnew, color='#000001')
pywinstyles.set_opacity(textload, color='#000001')
pywinstyles.set_opacity(loadinfo, color='#000001')
pywinstyles.set_opacity(profileloadbutton, color='#000001')
pywinstyles.set_opacity(backload, color='#000001')

def showpage(z):
    global count

    pages[count].pack_forget()
    count = z
    if count == 0:
        dpwel()
    elif count == 1:
        dpld()
    elif count == 2:
        dpnp()
    elif count == 3:
        dpep()


def dpwel():
    
    welcomepage.pack(fill =ctk.BOTH, expand = True)

    

def dpld():
    
    ldppage.pack(fill =ctk.BOTH, expand = True)
    

def dpnp():
   
    scnpage.pack(fill =ctk.BOTH, expand = True)
    


def dpep():
    
    edppage.pack(fill =ctk.BOTH, expand = True)
    







profiledir = "userprofiles"
if not os.path.exists(profiledir):
    os.makedirs(profiledir)






showpage(0)
root.mainloop()


