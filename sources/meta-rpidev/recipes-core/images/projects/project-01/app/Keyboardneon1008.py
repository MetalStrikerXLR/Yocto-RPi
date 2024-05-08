#1008

#
##################################################
######## Please Don't Remove Author Name #########
############### Thanks ###########################
##################################################
#
#
#26 July 2023
#1008: fixed background light grey color change on keys.
__author__ = '''

######################################################
                By                            
######################################################

    Suraj Singh


    surajsinghbisht054@gmail.com
    http://www.bitforestinfo.com/


######################################################
'''

# ========== Configurations ====================
BUTTON_BACKGROUND   = "black"
MAIN_FRAME_BACKGROUND  = "cornflowerblue"
BUTTON_LOOK    = "solid" #flat, groove, raised, ridge, solid, or sunken
TOP_BAR_TITLE    = "Python Virtual KeyBoard."
TOPBAR_BACKGROUND   = "skyblue"
TRANSPARENCY    = 1.0
FONT_COLOR     = "white"

# ==============================================

# import modules
try:
    import Tkinter
    import tkinter.font as font
except:
    import tkinter as Tkinter

#import pyautogui



        # =========================================
        # ===== Keyboard Configurations ===========
        # =========================================
caps = 1   #keyboard will start with caps 'on'.  Changed by "shift" button.
 
keys =  [

                ('1', '2', '3', '4', '5', '6', '7', '8', '9', '0',
                  'Back\nSpace'),
                ('q', 'w', 'e', 'r', 't', 'y', 'u', 'i', 'o', 'p',  '-'),
                (' Space ', 'a', 's', 'd', 'f', 'g', 'h', 'j', 'k', 'l'),
                ('Shift', 'z', 'x', 'c', 'v', 'b', 'n', 'm', '<-- ',' -->')


        ]


##  Frame Class
class Keyboard(Tkinter.Frame):
#   caps = 1   #keyboard will start with caps 'on'.  Changed by "shift" button.  
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
      
        self.target = None
        self.memory = ''
        Tkinter.Frame.__init__(self, *args, **kwargs)

        # Function For Creating Buttons
        self.create_frames_and_buttons_caps()
#        self.create_frames_and_buttons_smalls()

    # Function For Extracting Data From KeyBoard Table
    # and then provide us a well looking
    # keyboard gui
    def create_frames_and_buttons_smalls(self):
        # take section one by one
 #       for key_section in keys:   #four of these sections - one for each line.  Do one line at a time?
            # create Separate Frame For Every Section
 #           store_section_caps = Tkinter.Frame(self)   #create a frame for each section.  Pack into Keyboard frame.
  #          store_section_caps.pack(side='left', expand='yes', fill='both', padx=1, pady=1, ipadx=1, ipady=1)
 #           store_section_caps.place(x=22, y=50)
 #           for layer_keys in key_section:
            global store_layer
            store_layer = Tkinter.LabelFrame(self)  #LabelFrame for each lline????  Again???
            # store_layer.pack(side='top',expand='yes',fill='both')
            store_layer.pack(side='top', expand='yes', fill='both')  #pack in store section frame????
#            print ('pack store_layer')
            for key_bunch in keys:      #there are 4 bunches of keys, one bunch for each line in the keyboard
                store_key_frame = Tkinter.Frame(store_layer)  #create yet another frame for each line???????
                store_key_frame.pack(side='top', expand='yes', fill='both')
#                print ('pack key_frame')
                for k in key_bunch:
        #            k = k.capitalize()

                    if len(k) <= 3:
                        store_button = Tkinter.Button(store_key_frame, text=k, width=2, height=2, font=('LiberationMono-Bold', 22))
                    else:
                        store_button = Tkinter.Button(store_key_frame, text=k.center(1, ' '), height=2,font=('Arial',18))
#                       if " " in k:
#                          store_button['state'] = 'disable'
                    # flat, groove, raised, ridge, solid, or sunken
                  #  keyboardFont = font.Font(weight='bold')
                    store_button['relief'] = "raised"
#                    store_button['bg'] = "#d0d0d0"
                    store_button.config(bg='#d0d0d0',activebackground='#d0d0d0')
                 #   store_button[font] = keyboardFont
                    store_button['command'] = lambda q=k: self.button_command(q)
                    store_button.pack(side='left', fill='both', expand='yes')
 #                   print ('pack key')
            return
    def create_frames_and_buttons_caps(self):
        # take section one by one
 #       for key_section in keys:   #four of these sections - one for each line.  Do one line at a time?
            # create Separate Frame For Every Section
 #           store_section_caps = Tkinter.Frame(self)   #create a frame for each section.  Pack into Keyboard frame.
  #          store_section_caps.pack(side='left', expand='yes', fill='both', padx=1, pady=1, ipadx=1, ipady=1)
 #           store_section_caps.place(x=22, y=50)
 #           for layer_keys in key_section:
            global store_layer
            store_layer = Tkinter.LabelFrame(self)  #LabelFrame for each lline????  Again???
            # store_layer.pack(side='top',expand='yes',fill='both')
            store_layer.pack(side='top', expand='yes', fill='both')  #pack in store section frame????
            for key_bunch in keys:      #there are 4 bunches of keys, one bunch for each line in the keyboard
                store_key_frame = Tkinter.Frame(store_layer)  #create yet another frame for each line???????
                store_key_frame.pack(side='top', expand='yes', fill='both')
                for k in key_bunch:
                    if len(k) <= 3:
                        k = k.capitalize()
                        store_button = Tkinter.Button(store_key_frame, text=k, width=2, height=2, font=('LiberationMono-Bold', 22))
                    else:
                        store_button = Tkinter.Button(store_key_frame, text=k.center(1, ' '), height=2,font=('Arial',18))
#                       if " " in k:
#                          store_button['state'] = 'disable'
                    # flat, groove, raised, ridge, solid, or sunken
                  #  keyboardFont = font.Font(weight='bold')
                    store_button['relief'] = "raised"
                    store_button.config(bg='#d0d0d0',activebackground='#d0d0d0')
#                    store_button['bg'] = "#d0d0d0"
                 #   store_button[font] = keyboardFont
                    store_button['command'] = lambda q=k: self.button_command(q)
                    store_button.pack(side='left', fill='both', expand='yes')
            return

        # Function For Detecting Pressed Keyword.
    def insertc(self,event):  #insert character at location of the cursor
        global pos
        if self.target:
            text = self.get()  #get full line of text in Entry box
            text1 = text[:pos]  #split the text up to the current cursor position
            text2= text[pos:]   #text after the current cursor position
            text = text1 + event + text2  #insert character at the cursor
  #          text = text[:-1]
            self.clear()      #clear and repaint string (strings are immutable and can't be modified in Python!
            self.target.insert(0, text)
            self.target.icursor(pos+1)   #reset cursor to current insert position.
    def get(self):
        if self.target:
            return self.target.get()
    def clear(self):
        global pos
        if self.target:
            self.target.delete(0,'end')
    def backspace(self):
        global pos
        if self.target:
            text = self.get()
            text1 = text[:pos-1]
            text2= text[(pos):]
            text = text1 + text2
  #          text = text[:-1]
            self.clear()
            
            self.target.insert(0, text)
            self.target.icursor(pos-1)    #reset cursor back one space
    def show(self, entry):  #set the specific entry box link from external call.
        self.target = entry
        self.place(relx=0.5, rely=0.5, anchor='c')
    def move_cursor_left(self):
        global pos
        if self.target:
            pos = pos-1
            if pos<0: pos=0
            self.target.icursor(pos)
    def move_cursor_right(self):
        global pos
        if self.target:
            pos = pos+1
            if pos>30: pos=30
            self.target.icursor(pos)    
    
    def button_command(self, event):
        global pos,caps, store_layer
        print ("Button" )
        print (event)
        pos = self.target.index('insert')  #get current cursor position in string(starts at zero).
        text=event
        if ((event == 'Back\nSpace') | (event=='back')):
            print("Backspace")
            self.backspace()
            return
        elif ((event == ' Space ') | (event==' space ')):
            self.insertc(' ')
            return
        elif ((event == 'Enter') | (event=='enter')):
            self.destroy()
            return
 #           root.destroy()
        elif event == 'Shift':
            if (caps >= 1):
                print('shift, caps=1')
                caps=0   #change to small letters
     #               store_section_smalls.tkraise()
                store_layer.destroy()
                self.create_frames_and_buttons_smalls()
                return

            else:         
                print('shift, caps=0')
                caps=1  #return to capital letters
    #                store_section_caps.tkraise()
                store_layer.destroy()
                self.create_frames_and_buttons_caps()
                return

        elif event == '<-- ':
            self.move_cursor_left()
        elif event == ' -->':
            self.move_cursor_right()
            
        else: self.insertc(event)
        return


