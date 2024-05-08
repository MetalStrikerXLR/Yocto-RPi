#1.23   version number


#Copyright Neon Amps LLC  2023.  All rights reserved.


from NeonSplash1006 import *
from tkinter import *
from Keyboardneon1008 import *
import tkinter.font as font
import pickle
import time
import serial
from serial.threaded import ReaderThread, Protocol
import struct
from threading import Thread
from threading import Timer
import shutil           #for file copying during software update
import os               #utility for renaming files.
import copy
#from Options import *

#****Now down to only 5 playmodes:'home','manual',playsound','playsong','options'
#Need to track all these for ShutDownState and restart condition.  Want to bring up the screen
#exactly as it was left at turn-off if possible.  Settings for manual mode will be saved in sound [0].****

startup=True    #need this to tell frames which buttons to light up on the first screen to match the shutdown condition.
promptcycle=0

def startFSTimer():   #set up repeating timer for sending lightStateByte to FS
    #(in case it gets detached/reattached or when starting up)
    while runtimer:
            sendlightstatebyte()    #update FS lights
            time.sleep(2)   #wait 2 seconds to send again
    return

def PromptTimer():         #this makes the Play Sound, Save Sound, etc prompt flash every 1 seconds.
    global promptcycle
    while runtimer:
            #print ('looping\n',promptcycle)
            if promptcycle==0:
                    soundnotsaved.config(fg=white)
                    songnotsaved.config(fg=white)
                    time.sleep(1)
                    promptcycle=1
            else:
                    soundnotsaved.config(fg=black)
                    songnotsaved.config(fg=black)
                    time.sleep(1)
                    promptcycle=0
    return

ser=serial.Serial('/dev/serial0', 9600,timeout=1)   #set up serial port on GPIO14/15 (TX and RX).  Baud matches MB=9600kbps
#ser=serial.Serial('/dev/ttyS0', 9600,timeout=1)

def  writeUART(data):
    ser.write(data)       #(b'\x10\x02')
    print(ser.name)
    return

def readUART(res):     #get data from read function and decide on required action
    print ('readUART'+ str(res))
    if (res== b'\x01'):
        FS1Pressed()
        return
    if (res==b'\x02'):
        FS2Pressed()
        return
    if (res==b'\x03'):
        FS3Pressed()
        return
    if (res==b'\x04'):
        boostPressed()
        return
    if (res==b'\x08'):
        tremPressed()
        return
    if (res==b'\x10'):
        revPressed()
        return
    if (res==b'\x20'):
        brightPressed()
        return
    return

class SerialReaderProtocolRaw(Protocol):   #This is the thread to keep listening for UART data!!!
    tk_listener = None

    def connection_made(self,transport):
        if self.tk_listener is None:
            raise Exception("tk-listener not set")
        print ("Connected")
        return

    def data_received(self,data):   #this is only from Footswitch at the moment
        #For some reason, the first byte from FS is always ' '(blank) but we only need the 2nd byte (which is OK).
        print ("Got data")
        print(str(data))
 #       self.tk_listener.after(0,self.tk_listener.reverbPressed(), data.decode())

 #       if (data!=b'\x20'):
        readUART(data)  #Skip first byte.handles reading and interpreting command actions.
        return
        
longpushdelay = 2   #delay time in seconds for long push

def timer1start(self):
    global fsactive,timer1,timer2,timer3
    fsactive=1
    timer1=Timer(longpushdelay,longpush)
    print('timer1 start')
    timer1.start()
    try:
        timer2.cancel()
        timer3.cancel()
    except:
        return
    return

def timer2start(self):
    global fsactive,timer1,timer2,timer3
    fsactive=2
    timer2=Timer(longpushdelay,longpush)
    print('timer2 start')
    timer2.start()
    try:
        timer1.cancel()
        timer3.cancel()
    except:
        return
    return

def timer3start(self):
    global fsactive,timer1,timer2,timer3
    fsactive=3
    timer3=Timer(longpushdelay,longpush)
    print('timer3 start')
    timer3.start()
    try:
        timer1.cancel()
        timer2.cancel()
    except:
        return
    return

def timer1cancel(self):
    global fsactive,timer1,timer2,timer3
    if (timer1):     #if the timer has not reached the press and hold limit of 2 seconds, then shortpush
        timer1.cancel()
        print('timer1 cancel')
        FS1Pressed()    #shortpush
    else:
        timer1.cancel()
        return      #no need to do anything if the long push has already occurred.  Just clear the timer1.
    return

def timer2cancel(self):
    global fsactive,timer1,timer2,timer3
    if (timer2):     #if the timer has not reached the press and hold limit of 2 seconds, then shortpush
        timer2.cancel()
        FS2Pressed()    #shortpush
    else:
        timer2.cancel()
        return      #no need to do anything if the long push has already occurred.  Just clear the timer1.
    return

def timer3cancel(self):
    global fsactive,timer1,timer2,timer3
    if (timer3):     #if the timer has not reached the press and hold limit of 2 seconds, then shortpush
        timer3.cancel()
        FS3Pressed()    #shortpush
    else:
        timer3.cancel()
        return      #no need to do anything if the long push has already occurred.  Just clear the timer1.
    return

def longpush():
    if (fsactive==1):
        timer1.cancel()
        fsentryPressed(1)
    if (fsactive==2):
        fsentryPressed(2)
        timer2.cancel()
    if (fsactive==3):
        fsentryPressed(3)
        timer3.cancel()
    return
        
class Sound:
    def __init__(self,name,number,tonemode,trem,rev,boost,bright):
        self.name = name  #displayed sound name
        self.number = number    #sound number that stays with the name even when alphabetized.  This keeps sync with MB memories!
        self.tonemode = tonemode    #clean, crunch, fuzz
        self.trem = trem    #tremolo on/off
        self.PAB = boost
        self.rev = rev    #reverb on/off
        self.bright = bright
        return

def showsoundwindow():  #this updates the display (only) when in "playsound" mode to reflect the current soundtemp values.
    #Commands and actions for the MB or footswitch are located in the "xxxPressed" definitions and not here.
    global  playmode,soundtemp

    playmode='playsound'  #need this because we might have come directly from manual mode.
    print('showsoundwindow',soundtemp.name,soundtempold.name,soundtemp.tonemode)
    soundtemp=copy.copy(soundtempold)
            #Playsound mode.  Problem arises when switching back from a Song in which the
            #soundtemp was changed by a footswitch.
    soundEntry.delete(0,END)   #clear any previous sound name from the entry box
    if (soundtemp.number !=0):soundEntry.insert(0,str(soundtemp.number)+' '+soundtemp.name)    #now also showing the sound number to help with positioning in the list.

    labelPrompt.config(text=prompt13)
    labelPrompt1.config(text=prompt1)
    labelPrompt2.config(text=prompt9)
            #if a blank (new) memory slot was selected, change the "Edit Name" button to "Enter Name"
    if (soundtemp.name ==''):
        buttoneditname2.config(text='Enter\nName')
    else:
        buttoneditname2.config(text='Edit \nName')
    #update footswitch buttons here.

    if (soundtemp.tonemode=='clean'): 
        buttonFS1.config(bg=darkGreen,activebackground=darkGreen)
        canvasFS1.config(bg=darkGreen)        
    else: 
        buttonFS1.config(bg=buttonGrey,activebackground=buttonGrey)
        canvasFS1.config(bg=buttonGrey)
    if (soundtemp.tonemode=='crunch'): 
        buttonFS2.config(bg=brightYellow,activebackground=brightYellow)
        canvasFS2.config(bg=brightYellow)        
    else: 
        buttonFS2.config(bg=buttonGrey,activebackground=buttonGrey)
        canvasFS2.config(bg=buttonGrey) 
    if (soundtemp.tonemode=='fuzz'):
        print('3',soundtemp.name,soundtempold.name,soundtemp.tonemode)
        buttonFS3.config(bg=brightRed,activebackground=brightRed)
        canvasFS3.config(bg=brightRed)        
    else: 
        buttonFS3.config(bg=buttonGrey,activebackground=buttonGrey)
        canvasFS3.config(bg=buttonGrey)
    #Update top four tone buttons here.
    if (soundtemp.PAB==0):
        buttonBoost.config(bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    else:
        buttonBoost.config(bg=paleBlue, fg=black,activebackground=paleBlue,activeforeground=black)
    if (soundtemp.trem==0):
        buttonTrem.config(bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    else:
        buttonTrem.config(bg=white, fg=black,activebackground=white,activeforeground=black)
    if (soundtemp.rev==0):
        buttonRev.config(bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    else:
        buttonRev.config(bg=paleBlue, fg=black,activebackground=paleBlue,activeforeground=black)
    if (soundtemp.bright==0):
        buttonBright.config(bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    else:
        buttonBright.config(bg=brightYellow, fg=medRed,activebackground=brightYellow,activeforeground=medRed)
    checksoundnotsaved()   #if these soundtemp settings are not identical to those in permanent memory, warn user.
#    if (startup == False): restoresound()   #except for right after startup, move the motors to the new sound settings.
    updateshutdownstate()
    soundframe.tkraise()  
    return

class Song:   #only store the sound number for the footswitches, not the sound objects.  Otherwise, it won't update when you
            #rename a sound or change its characteristics!!
    def __init__(self,name,number,fs1,fs2,fs3):
        self.name = name
        self.number = number
        self.footswitch=[None,None,None,None,None]
        self.footswitch[1]= fs1  #These are sound numbers, not objects (anymore)
        self.footswitch[2]= fs2
        self.footswitch[3]= fs3
        return

def showsongwindow(fsactive):
    global playmode
    playmode = 'playsong'
    songEntry.delete(0,END)    #clean any previous entry from song title box
    songEntry.insert(0,str(songtemp.number)+' '+songtemp.name)    #now also showing the sound number to help with positioning in the list.
    songEntry.config(state='normal')
    print('showsongwindow',soundtemp.name)
#    print('playmode=', playmode)
    labelPromptSong.config(text=prompt15)
#    labelPromptSong.place(x=7, y=10,width=140, height=40)
    labelPromptSong1.config(text=prompt11)
#    labelPromptSong1.place(x=155, y=10,width=640, height=40)
    labelPromptSong2.config(text=prompt8)
    buttonFS1Song.config(text=('\n'+soundlist[songtemp.footswitch[1]].name))
    buttonFS2Song.config(text=('\n'+soundlist[songtemp.footswitch[2]].name))
    buttonFS3Song.config(text=('\n'+soundlist[songtemp.footswitch[3]].name))
    #update FS buttons:
    if (fsactive==1): 
        buttonFS1Song.config(bg=darkGreen,activebackground=darkGreen)
        canvasFS1Song.config(bg=darkGreen)        
    else: 
        buttonFS1Song.config(bg=buttonGrey,activebackground=buttonGrey)
        canvasFS1Song.config(bg=buttonGrey)
    if (fsactive==2): 
        buttonFS2Song.config(bg=brightYellow,activebackground=brightYellow)
        canvasFS2Song.config(bg=brightYellow)        
    else: 
        buttonFS2Song.config(bg=buttonGrey,activebackground=buttonGrey)
        canvasFS2Song.config(bg=buttonGrey) 
    if (fsactive==3): 
        buttonFS3Song.config(bg=brightRed,activebackground=brightRed)
        canvasFS3Song.config(bg=brightRed)        
    else: 
        buttonFS3Song.config(bg=buttonGrey,activebackground=buttonGrey)
        canvasFS3Song.config(bg=buttonGrey)

   #update top four tone buttons
       #Update top four tone buttons here.
    if (soundtemp.PAB==0):
        buttonBoostSong.config(bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    else:
        buttonBoostSong.config(bg=paleBlue, fg=black,activebackground=paleBlue,activeforeground=black)
    if (soundtemp.trem==0):
        buttonTremSong.config(bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    else:
        buttonTremSong.config(bg=white, fg=black,activebackground=white,activeforeground=black)
    if (soundtemp.rev==0):
        buttonRevSong.config(bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    else:
        buttonRevSong.config(bg=paleBlue, fg=black,activebackground=paleBlue,activeforeground=black)
    if (soundtemp.bright==0):
        buttonBrightSong.config(bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    else:
        buttonBrightSong.config(bg=brightYellow, fg=medRed,activebackground=brightYellow,activeforeground=medRed)
   
    if (songtemp.name ==''):
        buttoneditnameSong.config(text='Enter\nName')
    else:
        buttoneditnameSong.config(text='Edit \nName')
    checksoundnotsaved()
    updateshutdownstate()
    songframe.tkraise()
    return

def showmanualwindow()  :   
    global playmode,soundtemp
     #data for manual mode is stored in index = 0.
    print('show manual window',soundtemp.tonemode)
    playmode='manual'
    soundtemp=copy.copy(soundlist[0])  #always use 0 for manual settings
    #update footswitch buttons here.
    if (soundtemp.tonemode=='clean'): 
        buttonFS1manual.config(bg=darkGreen,activebackground=darkGreen)
        canvasFS1manual.config(bg=darkGreen)        
    else: 
        buttonFS1manual.config(bg=buttonGrey,activebackground=buttonGrey)
        canvasFS1manual.config(bg=buttonGrey)
    if (soundtemp.tonemode=='crunch'): 
        buttonFS2manual.config(bg=brightYellow,activebackground=brightYellow)
        canvasFS2manual.config(bg=brightYellow)        
    else: 
        buttonFS2manual.config(bg=buttonGrey,activebackground=buttonGrey)
        canvasFS2manual.config(bg=buttonGrey) 
    if (soundtemp.tonemode=='fuzz'): 
        buttonFS3manual.config(bg=brightRed,activebackground=brightRed)
        canvasFS3manual.config(bg=brightRed)        
    else: 
        buttonFS3manual.config(bg=buttonGrey,activebackground=buttonGrey)
        canvasFS3manual.config(bg=buttonGrey)
    #Update top four tone button colors here.
    if (soundtemp.PAB==0):
        buttonBoostmanual.config(bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    else:
        buttonBoostmanual.config(bg=paleBlue, fg=black,activebackground=paleBlue,activeforeground=black)
    if (soundtemp.trem==0):
        buttonTremmanual.config(bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    else:
        buttonTremmanual.config(bg=white, fg=black,activebackground=white,activeforeground=black)
    if (soundtemp.rev==0):
        buttonRevmanual.config(bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    else:
        buttonRevmanual.config(bg=paleBlue, fg=black,activebackground=paleBlue,activeforeground=black)
    if (soundtemp.bright==0):
        buttonBrightmanual.config(bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    else:
        buttonBrightmanual.config(bg=brightYellow, fg=medRed,activebackground=brightYellow,activeforeground=medRed)
    updateshutdownstate()   #Do it for every change to Manual mode.  **must also remember to save control settings.
 #Need to detect those changes on MB directly and save every time!!  Hmmmm.   
    manualframe.tkraise()
    return
   
 ########This section detects whether pickle files already exist.  If not, it creates initial versions.

soundlist=[]    #create a list of Sounds.  Number sounds in order.
                #Also create a "shutdown state" for sounds/songs as the default.
        #Save using pickle: playmode, index, fsactive.  Knob settings will not be saved
        #if changed from the stored sound control positions.  Index is the sound or
        #song list number.  Settings (incl tonemode) are taken from the soundstatebyte and the knob
        #positions are from those stored on the MB for that sound number.
if os.path.exists("/home/pi/GuitarAmpSoftware/sounds.pickle"):
    pickle_in = open ("/home/pi/GuitarAmpSoftware/sounds.pickle", "rb")
    soundlist = pickle.load(pickle_in)
    pickle_in.close()
else:
    soundlist.append(Sound("",0,'clean',0,0, 0,0))    #need a "blank" sound for non-used footswitch positions
    soundlist.append(Sound('Super clean',1,'clean', 0, 0, 0, 0))
    soundlist.append(Sound('Funky1',2,'crunch', 0,1, 0, 0))
    soundlist.append(Sound('Fuzz blast',3,'fuzz', 0, 0, 0, 0))
    soundlist.append(Sound('A new sound',4,'clean',1,0, 0, 0))
    for n in range (5,50):
        soundlist.append(Sound('',n,'clean',0,0, 0,0))
        n += 1
    pickle_out = open("/home/pi/GuitarAmpSoftware/sounds.pickle", "wb")
    pickle.dump(soundlist, pickle_out)
    pickle_out.close()
    print('start',soundlist[0].tonemode)

songlist=[]     #create a list of Songs

if os.path.exists("/home/pi/GuitarAmpSoftware/songs.pickle"):
    pickle_in = open ("/home/pi/GuitarAmpSoftware/songs.pickle", "rb")
    songlist = pickle.load(pickle_in)
    pickle_in.close()

else:
    songlist.append(Song("",0,1,1,1))
    songlist.append(Song("First Song",1,1,2,3))
    songlist.append(Song('Second song',2,4,1,2))
    songlist.append(Song('Third song',3,3,2,4))
    songlist.append(Song('Fourth song',4,1,2,3))
    songlist.append(Song('Fifth song',5,2,3,4))
    for n in range (6,50):
        songlist.append(Song('',n,1,2,3))
        n += 1
    pickle_out = open("/home/pi/GuitarAmpSoftware/songs.pickle", "wb")
    pickle.dump(songlist, pickle_out)
    pickle_out.close()

class Shutdownstate:   #for manual mode, this remembers all the specific settings.  For playsound or playsong it uses the last "save changes" values.
    def __init__(self,playmode2,tonemode2,soundtemp2,songtemp2,trem2,rev2,bright2,boost2,fsactive2,soundold2):
        self.playmode2 = playmode2
        self.tonemode = tonemode2
        self.soundtemp = soundtemp2    #this is the subscript number in the soundlist[] array
        self.songtemp = songtemp2   #this is the subscript number in the songlist[] array
        self.trem = trem2
        self.rev = rev2
        self.bright = bright2
        self.PAB = boost2        
        self.fsactive2 = fsactive2    #tremolo on/off
        self.soundold = soundold2    #this is the subscript number in the soundlist[] array
        return

shutdownstate=Shutdownstate('home','clean',1,1,0,0,0,0,1,1)  #default values
print('shutdownstate',shutdownstate.playmode2, shutdownstate.tonemode, shutdownstate.soundtemp,shutdownstate.songtemp,shutdownstate.trem,shutdownstate.rev,shutdownstate.bright,shutdownstate.PAB,shutdownstate.fsactive2,shutdownstate.soundold)

if os.path.exists("/home/pi/GuitarAmpSoftware/shutdown.pickle"):
    #get back last state at amp shutdown
    pickle_in = open ("/home/pi/GuitarAmpSoftware/shutdown.pickle", "rb")
    shutdownstate = pickle.load(pickle_in)
    pickle_in.close()
    print('sds2',shutdownstate.playmode2, shutdownstate.tonemode, shutdownstate.soundtemp,shutdownstate.songtemp,shutdownstate.trem,shutdownstate.rev,shutdownstate.bright,shutdownstate.PAB,shutdownstate.fsactive2,shutdownstate.soundold)

else:  #setup shutdownstate file for the first time.
#    shutdownstate=Shutdownstate('home',1,1,1)  #default: first sound, first song, first FS active.  Home screen.
    pickle_out = open("/home/pi/GuitarAmpSoftware/shutdown.pickle", "wb")
    pickle.dump(shutdownstate, pickle_out)
    pickle_out.close()

#############These need to be set to the previously saved condition when amp was turned off.
    #Have to do here because they are referenced later on in the program.
playmode = copy.copy(shutdownstate.playmode2)
print('sds3',shutdownstate.playmode2, shutdownstate.tonemode, shutdownstate.soundtemp,shutdownstate.songtemp,shutdownstate.trem,shutdownstate.rev,shutdownstate.bright,shutdownstate.PAB,shutdownstate.fsactive2,shutdownstate.soundold)

soundtemp=copy.copy(soundlist[shutdownstate.soundtemp])
songtemp=copy.copy(songlist[shutdownstate.songtemp])
fsactive=copy.copy(shutdownstate.fsactive2)
if playmode=='playsong':    #in case we are in the song mode at startup
    soundtemp=copy.copy(soundlist[songtemp.footswitch[fsactive]])
# print(shutdownstate.soundold)
soundtempold=copy.copy(soundlist[shutdownstate.soundold])   #used to remember the previous sound for the Play Sounds screen.
    #which can otherwise get overridden by the Play Song/FS sound selection or manual play.
if (soundtempold.number==0): soundtempold = copy.copy(soundlist[1])  #default other than [0]
soundtemp.trem = copy.copy(shutdownstate.trem)
soundtemp.rev = copy.copy(shutdownstate.rev)
soundtemp.PAB = copy.copy(shutdownstate.PAB)
soundtemp.bright = copy.copy(shutdownstate.bright)
mute = 0


def sendsoundstatebyte() : #send a command to the MB to update the mode/relays (only) after a button has been pushed.
#    global tonemode
    #first construct the soundStateByte from the current settings of soundtemp.
#also send update for lights to FS.
    ssb=int('00000000',2)   #start with blank ssb and add each bit
    tm=int('00000001',2)  #default to clean just in case
    if (soundtemp.tonemode=='clean'): tm=int('00000001',2)  #convert to integer using base 2.
    if (soundtemp.tonemode=='crunch') : tm=int('00000010',2)
    if (soundtemp.tonemode=='fuzz'): tm=int('00000011',2)

    ssb = (ssb | tm)      #this is a bit-wise OR to add the correct mode "1's" to the ssb byte
    if (soundtemp.rev==1) : ssb = (ssb | int('00010000',2))
    if (soundtemp.trem==1) : ssb = (ssb | int('00001000',2))
    if (soundtemp.PAB==1) : ssb = (ssb | int('00000100',2))   #boost
    if (soundtemp.bright==1) : ssb = (ssb | int('00100000',2))
    if (mute==1) : ssb = (ssb | int('01000000',2))

    ssb2=struct.pack("B",ssb)       #!!!!!!this works to send single byte.  Only thing that does!! Crazy.
    print('sendsoundstatebyte ', ssb2)
    ser.write(b'\xC4')    #first byte - tell MB this is a command to update relays.
    ser.write(ssb2)    #2nd byte is the soundStateByte to MB
    sendlightstatebyte()    #also update FS lights.  These can also be updated independently.
    return


def sendlightstatebyte():  # send command to FS to update lights.
    global playmode, fsactive

        #same as soundStateByte for sounds but different for Songs since FS1, 2, 3 correspond to
        #sounds and not to tonemode!!

    ssb=int('00000000',2)   #start with blank ssb and add each bit
    if (soundtemp.rev==1) : ssb = (ssb | int('00010000',2))
    if (soundtemp.trem==1) : ssb = (ssb | int('00001000',2))
    if (soundtemp.PAB==1) : ssb = (ssb | int('00000100',2))   #boost
    if (soundtemp.bright==1) : ssb = (ssb | int('00100000',2))
    if (mute==1) : ssb = (ssb | int('01000000',2))
    if (playmode == 'playsong'):    #redo data byte for FS light if in song mode.
        if (fsactive==1): tm=int('00000001',2)  #convert to integer using base 2.
        if (fsactive==2) : tm=int('00000010',2)
        if (fsactive==3): tm=int('00000011',2)
#        print(fsactive)
        ssb = (ssb | tm)      #this is a bit-wise OR to add the correct mode "1's" to the ssb byte
        ssb2=struct.pack("B",ssb)
        ser.write(b'\x81')  #Command 0b1000001 tells FS to update lights.
        ser.write(ssb2)     #update the FS lights to match setting.
        return
    if (playmode == 'playsound' or playmode=='manual'):    #redo data byte for FS light if in song mode.
        tm=int('00000001',2)  #default to clean just in case
        if (soundtemp.tonemode=='clean'): tm=int('00000001',2)  #convert to integer using base 2.
        if (soundtemp.tonemode=='crunch') : tm=int('00000010',2)
        if (soundtemp.tonemode=='fuzz'): tm=int('00000011',2)
        ssb = (ssb | tm)      #this is a bit-wise OR to add the correct mode "1's" to the ssb byte
        ssb2=struct.pack("B",ssb)
        print('sendlightstatebyte ',ssb)
        ser.write(b'\x81')  #Command 0b1000001 tells FS to update lights.
        ser.write(ssb2)     #update the FS lights to match setting.
    return

def sendsavesound():    #send command to MB to save control position settings and soundStateByte
    ser.write(b'\xC1')  #command to MB to save settings.
    snum=struct.pack("B",soundtemp.number)  #memory slot number to save settings.  "B" means convert soundtemp.number to byte.
    ser.write(snum)     #2nd byte is the memory number
 #   print('save sound')
 #   print(snum)
    return

def restoresound():     #send command to MB to retrieve control settings for given memory location (soundtemp.number)
    ser.write(b'\xC2')  #command to restore
    snum=struct.pack("B",soundtemp.number)  #"B" is for convert soundgtemp.number to byte (I think).
    ser.write(snum)     #tell MB which memory slot to retrieve
    print('restore sound  ',snum)
    return

def FS1Pressed():   #change tonemode or selected sound
    global soundtemp, fsactive, soundtempold,soundlist
    print('FS1 pressed')    
    if (playmode=='playsound'):
        soundtemp.tonemode = 'clean'        
        soundtempold=copy.copy(soundtemp)  #for playsound mode recall
        sendsoundstatebyte()    #update the MB relays and FS lights.  Not motors.
        showsoundwindow()
    elif (playmode=='manual'):    #put footswitch button colors (playsound mode) or  FS sound names (playsong mode)
        soundtemp.tonemode='clean'  #for manual mode recall
        updateshutdownstate()  #done for every change in manual mode only
        sendsoundstatebyte()    #update the MB relays and FS lights.  Not motors.
        print ('FS1', soundlist[0].tonemode)
        showmanualwindow()
    elif (playmode=='playsong'):
        soundtemp=copy.copy(soundlist[songtemp.footswitch[1]])  #switch to new sound
        fsactive = 1
        sendsoundstatebyte()    #update the MB relays, motors, and FS lights.
        restoresound()  #this does the motors to match the sound for FS1.
        showsongwindow(1)  #re-paint the Songs screen.
    return
    

def FS2Pressed():    #change tonemode or selected sound
    global soundtemp,fsactive, soundtempold,soundlist
    print('FS2 pressed')
    if (playmode=='playsound'):
        soundtemp.tonemode = 'crunch'        
        soundtempold=copy.copy(soundtemp)  #for playsound mode recall
        sendsoundstatebyte()    #update the MB relays and FS lights.  Not motors.
        showsoundwindow()
    elif (playmode=='manual'):    #put footswitch button colors (playsound mode) or  FS sound names (playsong mode)
        soundtemp.tonemode='crunch'  #for manual mode recall
        updateshutdownstate()  #done for every change in manual mode only
        sendsoundstatebyte()    #update the MB relays and FS lights.  Not motors.
        showmanualwindow()
    elif (playmode=='playsong'):
        soundtemp=copy.copy(soundlist[songtemp.footswitch[2]])  #switch to new sound
        fsactive = 2
        sendsoundstatebyte()    #update the MB relays, motors, and FS lights.
        restoresound()  #this does the motors to match the sound for FS1.
        showsongwindow(2)  #re-paint the Songs screen.
    return
def FS3Pressed():    #change tonemode or selected sound
    global soundtemp, fsactive, soundtempold,soundlist
    print('FS3 pressed')
    if (playmode=='playsound'):
        soundtemp.tonemode = 'fuzz'        
        soundtempold=copy.copy(soundtemp)  #for playsound mode recall
        sendsoundstatebyte()    #update the MB relays and FS lights.  Not motors.
        showsoundwindow()
    elif (playmode=='manual'):    #put footswitch button colors (playsound mode) or  FS sound names (playsong mode)
        soundtemp.tonemode='fuzz'  #for manual mode recall
        updateshutdownstate()  #done for every change in manual mode only
        sendsoundstatebyte()    #update the MB relays and FS lights.  Not motors.
        showmanualwindow()
    elif (playmode=='playsong'):
        soundtemp=copy.copy(soundlist[songtemp.footswitch[3]])  #switch to new sound
        fsactive = 3
        sendsoundstatebyte()    #update the MB relays, motors, and FS lights.
        restoresound()  #this does the motors to match the sound for FS1.
        showsongwindow(3)  #re-paint the Songs screen.
    return
def tremPressed():  #toggle and update soundtemp
    global soundtemp,soundtempold
    if (soundtemp.trem==0):  #0=off
        soundtemp.trem=1
    else :
        soundtemp.trem=0
    if (playmode=='playsound'):      
        soundtempold=copy.copy(soundtemp)  #for playsound mode recall
        sendsoundstatebyte()    #update the MB relays and FS lights.  Not motors.
        showsoundwindow()
    elif (playmode=='manual'):    #put footswitch button colors (playsound mode) or  FS sound names (playsong mode)
        soundtemp.trem=copy.copy(soundtemp.trem)  #for manual mode recall
        updateshutdownstate()  #done for every change in manual mode only
        sendsoundstatebyte()    #update the MB relays and FS lights.  Not motors.
        showmanualwindow()
    elif (playmode=='playsong'):
        sendsoundstatebyte()    #update the MB relays, motors, and FS lights.
        showsongwindow(fsactive)  #re-paint the Songs screen.
    return

def revPressed():   #toggle and note current on/off status
    global soundtemp,soundtempold
    if (soundtemp.rev==0):
        soundtemp.rev=1
    else:
        soundtemp.rev=0
    if (playmode=='playsound'):      
        soundtempold=copy.copy(soundtemp)  #for playsound mode recall
        sendsoundstatebyte()    #update the MB relays and FS lights.  Not motors.
        showsoundwindow()
    elif (playmode=='manual'):    #put footswitch button colors (playsound mode) or  FS sound names (playsong mode)
        soundtemp.rev=copy.copy(soundtemp.rev)  #for manual mode recall
        updateshutdownstate()  #done for every change in manual mode only
        sendsoundstatebyte()    #update the MB relays and FS lights.  Not motors.
        showmanualwindow()
    elif (playmode=='playsong'):
        sendsoundstatebyte()    #update the MB relays, motors, and FS lights.
        showsongwindow(fsactive)  #re-paint the Songs screen.
    return

def boostPressed():   #toggle and note current on/off status
    global soundtemp,soundtempold
    print ('PABin', soundtemp.PAB)
    if (soundtemp.PAB==0):
        soundtemp.PAB=1
    else:
        soundtemp.PAB=0
    if (playmode=='playsound'):      
        soundtempold=copy.copy(soundtemp)  #for playsound mode recall
        sendsoundstatebyte()    #update the MB relays and FS lights.  Not motors.
        showsoundwindow()
    elif (playmode=='manual'):    #put footswitch button colors (playsound mode) or  FS sound names (playsong mode)
        soundtemp.PAB=copy.copy(soundtemp.PAB)  #for manual mode recall
        updateshutdownstate()  #done for every change in manual mode only
        sendsoundstatebyte()    #update the MB relays and FS lights.  Not motors.
        showmanualwindow()
    elif (playmode=='playsong'):
        sendsoundstatebyte()    #update the MB relays, motors, and FS lights.
        showsongwindow(fsactive)  #re-paint the Songs screen.
    return


def brightPressed():   #toggle and note current on/off status
    global soundtemp,soundtempold
    if (soundtemp.bright==0):
        soundtemp.bright=1
    else:
        soundtemp.bright=0
    if (playmode=='playsound'):      
        soundtempold=copy.copy(soundtemp)  #for playsound mode recall
        sendsoundstatebyte()    #update the MB relays and FS lights.  Not motors.
        showsoundwindow()
    elif (playmode=='manual'):    #put footswitch button colors (playsound mode) or  FS sound names (playsong mode)
        soundtemp.bright=copy.copy(soundtemp.bright)  #for manual mode recall
        updateshutdownstate()  #done for every change in manual mode only
        sendsoundstatebyte()    #update the MB relays and FS lights.  Not motors.
        showmanualwindow()
    elif (playmode=='playsong'):
        sendsoundstatebyte()    #update the MB relays, motors, and FS lights.
        showsongwindow(fsactive)  #re-paint the Songs screen.
    return

def checksoundnotsaved():        #this puts a warning prompt to alert user to save the modified Sound or Song
    global soundnotsaved,songnotsaved
    print('checksoundnotsave', playmode)
                    #get the actual stored values for comparison.
    pickle_in = open ("/home/pi/GuitarAmpSoftware/sounds.pickle", "rb")
    soundlist = pickle.load(pickle_in)
    pickle_in.close()  
    if playmode == 'playsound':

     
        if (soundtemp.trem != soundlist[soundtemp.number].trem
                or soundtemp.rev != soundlist[soundtemp.number].rev
                or soundtemp.bright != soundlist[soundtemp.number].bright
                or soundtemp.PAB != soundlist[soundtemp.number].PAB
                or soundtemp.tonemode != soundlist[soundtemp.number].tonemode):
            soundnotsaved.place(x=432, y=0, width=100, height=58)   
        else: soundnotsaved.place_forget()

    elif playmode == 'playsong':  #Only check for changed footswitch assignments in Songs mode.
        #Note:  somewhere the songlist value is being changed so must read in a new listing from memory to
            #get the actual stored values for comparison.
        pickle_in = open ("/home/pi/GuitarAmpSoftware/songs.pickle", "rb")
        songlist = pickle.load(pickle_in)
        pickle_in.close()       
        if (songtemp.footswitch[1] != songlist[songtemp.number].footswitch[1]
                or songtemp.footswitch[2] != songlist[songtemp.number].footswitch[2]
                or songtemp.footswitch[3] != songlist[songtemp.number].footswitch[3]
#                or soundtemp.trem != soundlist[soundtemp.number].trem
#                or soundtemp.rev != soundlist[soundtemp.number].rev
#                or soundtemp.bright != soundlist[soundtemp.number].bright
#                or soundtemp.PAB != soundlist[soundtemp.number].PAB
                ):
            songnotsaved.place(x=432, y=0, width=100, height=58)
        else: songnotsaved.place_forget()
    return

def mutePressed():
    global mute, buttonMute, buttonMuteSong
    if mute==0:   #if mute=0, there is no muting.
        mute=1    #so turn mute on.
        buttonMute.config(fg=lightGrey,bg=muteBright,activebackground=muteBright,activeforeground=lightGrey)
        buttonMutemanual.config(fg=lightGrey,bg=muteBright,activebackground=muteBright,activeforeground=lightGrey)
        buttonMuteSong.config(fg=lightGrey,bg=muteBright,activebackground=muteBright,activeforeground=lightGrey)
        win.update()
    else:
        mute=0
        buttonMute.config(bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
        buttonMutemanual.config(bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
        buttonMuteSong.config(bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
        win.update()
    sendsoundstatebyte()    #update the MB relays.
    return


def editentryPressed():
#Open keyboard to edit entry box. 
#get entry from entrybox (don't need to "pick" it)
#open new window3 and invoke keyboard to edit.
#save or cancel buttons.
    global playmode, songtemp, soundtemp,soundtempold
    #create new window to show keyboard and link to 'entrybox' for editing
    win3=Toplevel(win,padx=2,pady=2,bd=3,relief=RAISED,bg=paleGreen)
    win3.geometry('770x410+15+50')
    win3.overrideredirect(True)
    win3.wait_visibility()   #some noneselse to get grab to work!
    win3.grab_set()     #grab diables the underlying window.
    ef = Frame(win3)   #make a frame to hold the entry line
    ef.place(x=3, y=2)
    keyentry = Entry(ef,width=30,font=('Arial Unicode MS' ,20,'bold'))   #creat entry line box
    keyentry.pack() #show entry line
    
    #get current selection name and put it in the entry box
    #then set the cursor at the end of the current text
    #this can then be acted upon by the Keyboard Class instance (!!??)to edit the sound/song name.
    if (playmode == 'playsound'):
            keyentry.insert('end',soundtemp.name)
            labelPrompt1.config(text=prompt10)
    if (playmode=='playsong'):
            keyentry.insert('end',songtemp.name)
            labelPromptSong1.config(text=prompt10)
    keyentry.focus_set()    #show cursor

        #have to introduce these two button push routines before we reference them below. The DoneEntry function
        #must come after the instancing of the entry box so we can get the data entry info from it before it is destroyed!
    def doneentry():
        global songlist, soundlist,songtemp,soundtemp,soundtempold,fsactive,playmode
        #get the updated sound name from the entry widget
        if (playmode=='playsound'):
            soundlist[soundtemp.number].name=keyentry.get()   #update soundlist with new entry at index # = index
            #Must also set all the other sound parameters here!!! (Rev, Trem, Mode, Boost, Bright)
            soundlist[soundtemp.number].tonemode=copy.copy(soundtemp.tonemode)  #store current tonemode
            soundlist[soundtemp.number].rev=copy.copy(soundtemp.rev)
            soundlist[soundtemp.number].trem=copy.copy(soundtemp.trem)
            soundlist[soundtemp.number].PAB=copy.copy(soundtemp.PAB)
            soundlist[soundtemp.number].bright=copy.copy(soundtemp.bright)
#            print(soundlist[soundtemp.number].name)

            soundtemp = copy.copy(soundlist[soundtemp.number])
            soundtempold=copy.copy(soundtemp)
            sendsavesound()     #now tell MB to update saved memory settings for this sound slot
            showsoundwindow()
             #Save updated list and also save current sound for shutdown/restart.
            updateshutdownstate()
            pickle_out = open('/home/pi/GuitarAmpSoftware/sounds.pickle', 'wb')
            pickle.dump(soundlist, pickle_out)
            pickle_out.close()
#           print ('sound pickle out')
            
        if (playmode=='playsong'):
#            playmode='playsong'
            songlist[songtemp.number].name=keyentry.get()
            songtemp=copy.copy(songlist[songtemp.number])
            songlist[songtemp.number].footswitch[1]=copy.copy(songtemp.footswitch[1])
            songlist[songtemp.number].footswitch[2]=copy.copy(songtemp.footswitch[2])
            songlist[songtemp.number].footswitch[3]=copy.copy(songtemp.footswitch[3])
            updateshutdownstate()
            pickle_out = open('/home/pi/GuitarAmpSoftware/songs.pickle', 'wb')
            pickle.dump(songlist, pickle_out)
            pickle_out.close()
            showsongwindow(fsactive)
        win3.destroy()   #close keyboard window
        #save updated list to memory
        return

    def cancelentry():    #this is if you did make a memory slot selection but then cancelled during the editing process.
        win3.destroy()
        if (playmode=='playsound'):
            showsoundwindow()
        elif (playmode=='playsong'):
            showsongwindow(fsactive)
        return

    #add "Done" and "Cancel" buttons to stop the entry process, capture the entry, and close the win3 window.
    entrydone = Button(win3, text=('Done'), font=('Arial Unicode MS',20,'bold'),bg=brightGreen,fg=black,activebackground=brightGreen,activeforeground=textOff,command=doneentry)
    entrydone.place(x=580, y=0, height=60, width = 90)
    entrycancel = Button(win3, text=('Cancel'), font=('Arial Unicode MS',20,'bold'),bg=buttonGrey,fg=black,activebackground=buttonGrey,activeforeground=textOff,command=cancelentry)
    entrycancel.place(x=670, y=0, height=60, width=90)
    keyboard = Keyboard(win3)   #instance Keyboard to be used for input
    keyboard.place (x=0, y=26)  #(side='bottom', anchor='s')  #show keyboard below Entry box
    keyboard.show(keyentry) #all entry box editing takes place in the Keyboard Class functions
#    print ('kb')
#    mylist.bind("<<ListboxSelect>>",listpick)
    return

#open scrollbar to get sound or song selection.  Used in all 4 modes!
def entryboxPressed(pointless=None):
    global  soundtemp,songtemp,fsactive,soundtempold
    print("Entry Box Pressed  ", playmode)

    win2=Toplevel(win,bg=paleGreen, padx=10,pady=10,bd=3,relief=RAISED)
    win2.geometry('793x420+5+55')
    win2.overrideredirect(True)
    win2.wait_visibility()   #some noneselse to get grab to work!
    win2.grab_set()     #grab disables the underlying window.

    def cancel():
        win2.destroy()
        #restore previous screen:
        if playmode=='playsound': showsoundwindow()
        elif playmode=='playsong': showsongwindow(fsactive)

    my_scrollbar=Scrollbar(win2,width=52)
#    my_scrollbar.pack(side = RIGHT, fill = Y,padx=20,pady=30)
    my_scrollbar.place(x=586, y=0,width=92,height=395)
    mylist = Listbox(win2, yscrollcommand=my_scrollbar.set, highlightcolor=paleGreen,selectmode=SINGLE,font=('Arial Unicode MS', 26,'bold'))

    if (playmode == 'playsound'):  #fill list with Sound names
 #       print('playsound5')
        for line in range (1,50):
      #      mylist.insert(END, 'Sound Name '+str(line))
            mylist.insert(END, str(soundlist[line].number)+' '+soundlist[line].name)
        index1=soundtemp.number-1
        mylist.select_set(index1)
        mylist.activate(index1)
        mylist.see(index1-2)
        labelPrompt1.config(text=prompt2)

    elif (playmode == "playsong"):   #fill list with Song names.
        for line in range (1,50):
            mylist.insert(END, str(songlist[line].number)+' '+songlist[line].name)
        print('playsound6')
        index2=songtemp.number-1
        mylist.select_set(index2)
        mylist.activate(index2)
        mylist.see(index2-2)
        labelPromptSong1.config(text=prompt5)
    mylist.config(width=28)     #default is 20.  Need it wider!
    mylist.pack(side=LEFT, fill=BOTH,padx=15)
    my_scrollbar.config(command=mylist.yview)
    buttonCancel=Button(win2, text=('Cancel\n\u27A8'),bg=buttonGrey,fg=black,font=('Arial Unicode MS', 20,'bold'),activebackground=buttonGrey,command=cancel)
    buttonCancel.place(x=682, y=0, height=120,width=92)
    win.update()

#get selected item and print or whatever
    def listpick(event):
        global songlist, soundlist,songtemp,soundtemp,fsactive,playmode,soundtempold
        selection = event.widget.curselection()

        if selection:
            if (playmode == 'playsound'):
                index = selection[0]
#                print('rev1', soundtemp.rev)              
#                soundselect = event.widget.get(index) #                   this is actually the name, not the index  
                win2.destroy()

 #               print ('mem trem',soundlist[1].trem)
                soundtemp=copy.copy(soundlist[index+1])    #to correct for selection list starting at 0 but sounds start at 1
                soundtempold=copy.copy(soundtemp)   #save a copy of the current sound in "old".
 #               print(soundtemp.bright)
                restoresound()      #direct MB to bring up the control knob/mode settings for the newly selected sound
                if (soundtemp.name==''):
                        #Change prompt to guide user through keyboard.
                    labelPrompt1.config(text=prompt28)
                    editentryPressed()
                else: showsoundwindow()
#                print('1',soundtemp.name,soundtempold.name)
#                updateshutdownstate()
###*****Need to save new selection to shutdown pickle file if in Play mode!
 #               print ('sound pickle out2')

            elif (playmode == 'playsong'):
                index = selection[0]
#this is the name, not the index number                songselect = event.widget.get(index)
  #              print (index)
                win2.destroy()
                songtemp=copy.copy(songlist[index+1])     #to correct for selection list starting at 0 but sounds start at 1
 #               soundtemp=songtemp.fs1  #need to identify first song
                fsactive=1  #always start a new song entry on fs#1
                if (songtemp.name==''):
                    labelPromptSong1.config(text=prompt28)       
                    editentryPressed()
                else: showsongwindow(1)
 #               updateshutdownstate()

    mylist.bind("<<ListboxSelect>>",listpick)

 #Open scrollbar to mod footswitch sound selections. This is NOT a Save to memory function. Only use separate Button "Save Changes" for that.
def fsentryPressed(fsNumber): #(event, fsNumber):
    global  songtemp,soundtemp, fsactive
    print("FS entry Pressed1")
    win2=Toplevel(win,bg=paleGreen, padx=10,pady=10,bd=3,relief=RAISED)
    win2.geometry('793x420+5+55')
    win2.overrideredirect(True)
#   win2.wait_visibility()   #some noneselse to get grab to work!
#    win2.grab_set()     #grab disables the underlying window.
    my_scrollbar=Scrollbar(win2,width=52)
    my_scrollbar.place(x=586, y=0,width=92,height=395)  #this is the scroll bar arrows only - not the window with entries
    mylist = Listbox(win2, yscrollcommand=my_scrollbar.set, selectmode=SINGLE,font=('Arial Unicode MS', 26,'bold'))

    for line in range (1,50):

        mylist.insert(END, str(soundlist[line].number)+' '+soundlist[line].name)
    index1=songtemp.footswitch[fsNumber]-1
    mylist.select_set(index1)
    mylist.activate(index1)
    mylist.see(index1-2)

    mylist.config(width=28)     #default is 20.  Need it wider!
    mylist.pack(side=LEFT, fill=BOTH,padx=15)
    my_scrollbar.config(command=mylist.yview)
    if fsNumber==1:    labelPromptSong1.config(text=prompt17)
    if fsNumber==2:    labelPromptSong1.config(text=prompt18)
    if fsNumber==3:    labelPromptSong1.config(text=prompt19)
    win2.update()
    
    def cancel():
        win2.destroy()
        showsongwindow(fsNumber)
        return

    buttonCancel=Button(win2, text=('Cancel\n\u27A8'),bg=buttonGrey,fg=black,font=('Arial Unicode MS', 20,'bold'),activebackground=medRed,command=cancel)
    buttonCancel.place(x=682, y=0, height=120,width=92)

#get selected item and print or whatever
    def listpick(event):
        global fsactive,soundtemp,songtemp
        selection = event.widget.curselection()
        if selection:
            index = selection[0]+1
            print ('newFS1',index,songlist[songtemp.number].footswitch[fsNumber],songtemp.footswitch[fsNumber])
            songtemp.footswitch[fsNumber]=index   #footswitch[] is just a number of the sound in the soundlist, not the soundlist object!
            #must also update the FS value in the songlist array, then save.
#            songlist[songtemp.number].footswitch[fsNumber]=index
            print ('newFS2',index,songlist[songtemp.number].footswitch[fsNumber],songtemp.footswitch[fsNumber])
 #           fsactive=fsNumber
 #           soundtemp=soundlist[index]
            win2.destroy()                    #Save the whole list as an update to memory.
            sendsoundstatebyte()
            restoresound()   #must update the MB and FS to reflect new sound selection for this FS position.
            showsongwindow(fsNumber)
        return

    mylist.bind("<<ListboxSelect>>",listpick)
    return
  
def updateshutdownstate():  #saves the complete state info for the amp settings, even if different from the "saved" Sound or Song values. 
    #Lots of duplication here because the shudownstate object can't have other objects in it itself as far as I can figure out.
    global shutdownstate
    shutdownstate.tonemode = copy.copy(soundtemp.tonemode)
    shutdownstate.playmode2 = copy.copy(playmode)
    shutdownstate.soundtemp = copy.copy(soundtemp.number)  #save current sound  for shutdown
    shutdownstate.songtemp = copy.copy(songtemp.number) #save current song for shutdown
    shutdownstate.fsactive2 = copy.copy(fsactive)   
    shutdownstate.soundold= copy.copy(soundtempold.number)
    shutdownstate.trem = copy.copy(soundtemp.trem) 
    shutdownstate.rev = copy.copy(soundtemp.rev) 
    shutdownstate.PAB = copy.copy(soundtemp.PAB) 
    shutdownstate.bright = copy.copy(soundtemp.bright) 
#special case - save all changes if in the Manual mode to soundlist[0] memory because it doesn't otherwise get saved.
    if (playmode=='manual'):
        soundlist[0].tonemode=copy.copy(soundtemp.tonemode)  #Code similar to SaveMemory actions!
        soundlist[0].rev=copy.copy(soundtemp.rev)
        soundlist[0].trem=copy.copy(soundtemp.trem)
        soundlist[0].PAB=copy.copy(soundtemp.PAB)
        soundlist[0].bright=copy.copy(soundtemp.bright)
        pickle_out = open("/home/pi/GuitarAmpSoftware/sounds.pickle", "wb")
        pickle.dump(soundlist, pickle_out)  #this will update soundlist[0] in saved memory for restart in Manual mode.
        pickle_out.close()      

    pickle_out = open("/home/pi/GuitarAmpSoftware/shutdown.pickle", "wb")
    pickle.dump(shutdownstate, pickle_out)
    pickle_out.close()

    pickle_in = open ("/home/pi/GuitarAmpSoftware/shutdown.pickle", "rb")
    shutdownstate = pickle.load(pickle_in)
    pickle_in.close()
    print('updateshutdown',shutdownstate.playmode2,shutdownstate.tonemode, shutdownstate.soundtemp, shutdownstate.songtemp,shutdownstate.fsactive2,shutdownstate.soundold)
 #   print('trem,rev,boost,bright',shutdownstate.trem ,shutdownstate.rev,shutdownstate.PAB,shutdownstate.bright)
   
def updatesoundPressed():   #this does an immediate database update and save for the current sound using the controls as they are set.
    #It also updates the control knobs and MB relays.  Actions!
    global soundtempold
    print('updatesoundPressed')
    #save value in sound list.   Remember soundtemp already has the current tonemode, etc settings and the MB knows what the controls are set to.
    soundlist[soundtemp.number] = copy.copy(soundtemp)
    pickle_out = open('/home/pi/GuitarAmpSoftware/sounds.pickle', 'wb')
    pickle.dump(soundlist, pickle_out)
    pickle_out.close()
    sendsavesound()     #now tell MB to update saved memory settings for this sound slot
    labelPrompt2.config(fg=medRed,text='Sound updated to memory')
    soundframe.update()   #MUST do update function to display the change to text!!
    time.sleep(2)
    labelPrompt2.config(text=prompt9,fg=black)
    soundtempold=soundtemp
    showsoundwindow()
    return

def updatesongPressed():   #songtemp already set elsewhere with button pushes/fsentryPressed.  Just save to memory.
    print('updatesongPressed')
    songlist[songtemp.number].footswitch[1]=copy.copy(songtemp.footswitch[1])
    songlist[songtemp.number].footswitch[2]=copy.copy(songtemp.footswitch[2])
    songlist[songtemp.number].footswitch[3]=copy.copy(songtemp.footswitch[3])
    pickle_out = open('/home/pi/GuitarAmpSoftware/songs.pickle', 'wb')
    pickle.dump(songlist, pickle_out)
    pickle_out.close()
#    showsongwindow(fsactive)
    labelPromptSong2.config(fg=medRed,text='Song updated to memory')
    songframe.update()
    time.sleep(2)
    labelPromptSong2.config(text=prompt9,fg=black)
    showsongwindow(fsactive)
    return

def optionsPressed():   #highlight Options button, bring up options screen for selections.
    global options,fsactive
    optionsframe.tkraise()

    return

def option2Pressed():   #Alphabetize sounds
    return

def option3Pressed():   #Alphabetize songs
    return

def option4Pressed():   #startup options
    return

def option5Pressed():   #software update
    option5frame.tkraise()
    return

def softwareupdatecancel():
    global options
    options=0    #go back to regular options screen
    option4Prompt5.place_forget()
    optionsPressed()
    return

def optionscancel():
    global options
#    options=1    #go back to regular options screen
    homePressed()
    return
def saveasasound():
    global soundtemp, soundtempold
    soundtempold=soundtemp #use values from manual.
    showsoundwindow()
    return

def homePressed():
    homeframe.tkraise()
    return

def home2Pressed():   #play existing sounds
    global playmode
    playmode='playsound'
    updateshutdownstate()
    showsoundwindow()
    return

def home3Pressed():     #play existing songs
    global playmode
    playmode='playsong'
    updateshutdownstate()
    showsongwindow(fsactive)
    return

def home6Pressed():     #manual -
    global playmode
    playmode='manual'
    updateshutdownstate()
    showmanualwindow()
    return

def home7Pressed():     #settings
    global playmode
    playmode='options'
    updateshutdownstate()
    optionsPressed()
    return


#Update process:  1) detect new directory on USB stick.  2) compare old/new version numbers. 3) copy entire new directory from USB to RPi.
# 4) if successful copy, rename old and new directories. 5) restart RPi.
#  Note:  the version number is now embedded in the top line of Fastone.py as  #1023 = v1.23

option4prompt1 = 'Cannot find required files on USB stick.\nPlease make sure stick is inserted in back of display. Hit BACK to return to Options menu.'
option4prompt2 = 'Version on USB stick is not newer than current version. Press '"Update anyway"' to proceed or '"Cancel"' to stop.'
option4prompt3 = 'Files missing or corrupted. Hit BACK to return to Options menu.'
option4prompt4 = 'Update complete!  Restarting amp control panel in 5 seconds. Please keep amp turned on.'


def softwareupdate():  #start software update.  Check for files, etc and send messages as necessary.
   global optionsframe
   try:     #try to open the Fastonenew directory on the USB stick
      versionfile = open('/media/pi/UPDATE/Version.txt', 'r')
      versionnew=versionfile.readline()[1:5]    #get 4 characters after the # sign at the beginning of the line.
      print('versionnew', versionnew)
   except:
      option4Prompt5.config(text=option4prompt1)
      option4Prompt5.place(x=125, y=230,width=550, height=240) #print message to user that the USB does not contain the right files (or there's no USB at all).
      return
   else:
      option4Symbol1.config(text='\u2713',  font=('Arial Unicode MS' ,20,'bold'))    #show check mark symbol.
      optionsframe.update()
      time.sleep(1)
   try:     #see if version is newer than the one already installed
        versionfileold = open('/home/pi/.config/autostart/laredov16.desktop', 'r')
        print('desktop file opened')
        versionold=versionfileold.readline()    # get first line in the file.  Has the version number but starts with 'Comment='.
        versionold=versionfileold.readline()    #get to 2nd line
        versionold=versionold[8:12]        #get characters 8-11, the version number after the #     print (versioinold)
        print('versionold', versionold)
        if versionnew <= versionold:
           option4Prompt5.config(text=option4prompt2)
           option4Prompt5.place(x=125, y=350,width=550, height=130) #print message to user that the USB does not contain the right files (or there's no USB at all).
           return
   except:
      option4Prompt5.config(text=option4prompt3)        #if version.txt file is somehow corrupted.
      option4Prompt5.place(x=125, y=350,width=550, height=130) #print message to user that the USB does not contain the right files (or there's no USB at all).
      return
   else:
      option4Symbol2.config(text='\u2713',  font=('Arial Unicode MS' ,20,'bold'))    #show check mark symbol.
      optionsframe.update()
      time.sleep(1)
   try:   #if got to here, we want to start doing the update.  The files are listed in the Version.txt file on the USB stick.
           #We/ve already read the first line with the update version number so now we get the other file names until we hit
           #'Fastone.py' which is the new autostart file.
      xfile = versionfile.readline()    #get 2nd line in Version.txt file
      xfile = xfile.strip()     #remove \n from end of the line.
      print ('xfile',xfile)
      while (xfile != 'laredov16.desktop'):     #keep getting new file names and copying them until we hit the last file "Fastone.py".

          if os.path.isfile('/home/pi/GuitarAmpSoftware/'+ xfile):
              print (xfile, ' is already copied')           #dummy statement
          else:
              shutil.copy('/media/pi/UPDATE/'+ xfile,'/home/pi/GuitarAmpSoftware')
              print ('copying ', xfile)
          xfile = versionfile.readline()    #get next file name from Version.txt.  Quit when you hit 'Fastone.py'
          xfile = xfile.strip()         #remove \n from end of the line.
   except:
      option4Prompt5.config(text=option4prompt3)
      option4Prompt5.place(x=125, y=350,width=550, height=130) #print message to user that the USB does not contain the right files (or there's no USB at all).
#need to put back the original files if there is an exception.  Need to write that code and send message.
      return

      #if got to here, successfully copied the new files.  Now swap out the Fastone autostart file to point to the new FastoneXXXX.py file.
      #remember xfile now equals the new Fastone.py  autostart file
   try:    #Rename existing Fastone.py file to "old" and "old" file to "older" before copying new files.
           #Delete "older" files before renaming (only keep 2 old copies). Then copy latest version of file.
           #This is the autostart link file which points to the current/new FastoneXXXX.py file with the actual program.
      print('laredov16.desktop')
      if os.path.isfile('/home/pi/.config/autostart/laredov16.desktop.older'):  #does the "older" version exist already?
        os.remove('/home/pi/.config/autostart/laredov16.desktop.older')	#if so, then delete it.
        print('removed desktop.older')
      if os.path.isfile('/home/pi/.config/autostart/laredov16.desktop.old'):  #does the "old" version exist already?
         os.rename('/home/pi/.config/autostart/laredov16.desktop.old','/home/pi/.config/autostart/laredov16.desktop.older')
         print('removed desktop.old')
      if os.path.isfile('/home/pi/.config/autostart/laredov16.desktop'):  #does the "old" version exist already?
         os.rename('/home/pi/.config/autostart/laredov16.desktop','/home/pi/.config/autostart/laredov16.desktop.old')
         print('renamed desktop')
      shutil.copy ('/media/pi/UPDATE/laredov16.desktop','/home/pi/.config/autostart')   #now copy the new autostart file.
      print('copied new .desktop')
      time.sleep(2)
   except:
      print('laredov16.desktop exception')
      option4Prompt5.config(text=option4prompt3)
      option4Prompt5.place(x=125, y=350,width=550, height=130) #print message to user that the USB does not contain the right files (or there's no USB at all).
#need to put back the original autostart file if there is an exception.
      os.rename('/home/pi/.config/autostart/laredov16.desktop.old','/home/pi/.config/autostart/laredov16.desktop')

      return
   else:
      option4Symbol3.config(text='\u2713',  font=('Arial Unicode MS' ,20,'bold'))     #show check mark symbol.
      optionsframe.update()
      time.sleep(1)
      option4Symbol4.config(text='\u2713',  font=('Arial Unicode MS' ,20,'bold'))   #show check mark symbol.
      optionsframe.update()
      time.sleep(1)

      option4Prompt5.config(text=option4prompt4)
      option4Prompt5.place(x=125, y=350,width=550, height=130) #print message to user the update is OK and will restart in 5 seconds.
      optionsframe.update()
      time.sleep(5)  #leave message on board for 5 seconds then restart.
      os.system('sudo reboot')   #immediate restart


   return


 ################################### main window is here.


##cleanDull = "#c1f59f"
##cleanBright = "#039967"
##ODDull = "#f0f0a3"
##ODBright ="#039967"
##ODMaxDull="#f2a699"
##ODMaxBright="#039967"
##tremDull="#b6d1fc"
##tremBright="#039967"
##revDull="#f7e1c6"
##revBright="#039967"
black='#000000'
white='#ffffff'
lightRed="#f59393"
lightmedRed='#fa8282'
medRed='#ff5050'
brightRed='#fa8282' #was'#f74f4f'
saveYellow="#fcf177"
brightYellow='#e6d953'
paleGreen='#a5cfaa'
palerGreen='#b5ebbb'
lightGreen='#32c775'
medGreen='#709488'
darkerGreen='#7dd48a'
darkGreen='#4de8b4' #"#18d998"
brightGreen='#00ee6c'
muteDull="#c0c1c2"
muteBright="#000000"
textBright = "#F5F5F5"
textDull = "#1d1d1d"
textOff='#000000'  #'#7d7d7d'
bgGrey='#dadada'
lightGrey="#eeeeee"
buttonGrey="#dadada"
greyHighlight="#fcf177"
darkGrey='#bbbbbb'
paleYellow='#deda5d'
palerYellow='#dfe687'
lightYellow='#f0f0a3'
darkerYellow='#faed37'
paleBlue='#a1cdf0'
palerBlue='#9ed3ff'
lightBlue='#6ba5c9'
brightBlue='#61c1ed'
paleWhite='#ebebeb'
songsOff='#e1f2f7'
songsOn='#6fd8f7'
soundsOff='#f5f4be'
soundsOn='#fff152'
hotPink='#ed2fa8'
paleOrange='#facf5a'
mediumOrange='#ffbd08'
medViolet='#cca7db'
brightViolet='#ca4fff'
medTan='#d1b577'
prompt1 = 'Touch Sound name below to play, modify, or create a Sound.'  #Play sound frame top.
prompt2 = 'Use scrollbar and touch list to change Sound.'  #Entry box pressed, song.
prompt3 = 'Use scrollbar and touch list to select Sound memory.'  #Save sound or Save song.
prompt4 = 'Use keyboard to enter/edit name.'
prompt5 = 'Use scrollbar and touch list to change Song.'
prompt6 = 'Touch a footswitch button below to change its assigned Sound.\nThen press "Save to Memory" button.'
prompt7 = 'Touch Song name below to create or modify.' #Assign Sounds to footswitches.'
prompt8 = 'Use control knobs, footswitches or the touch screen below to change \nsettings. Press and hold footswitch buttons to change assigned sound.\nThen press "Save Changes" button to save footswitch assignments.'
prompt9 = 'Use control knobs, footswitches or the touch screen below to change \nsettings. Then press "Save Changes" button to save changes.'
prompt10 ='Use keyboard to enter/edit name.'
prompt11 = 'Touch Song name below to play, modify, or create a Song.'  #Play song frame top.
prompt12 = 'Touch Sound name below to create or modify. ' #'Set all tone settings as desired first.'
prompt13 = 'SOUNDS'
prompt14 = 'CREATE SOUND'
prompt15 = 'SONGS'
prompt16 = 'CREATE SONG'
prompt17 = 'Assign Sound to footswitch A. Use scrollbar & touch screen.'   #'Assign Sound to footswitch A. Use arrows to scroll.'
prompt18 = 'Assign Sound to footswitch B. Use scrollbar & touch screen.'
prompt19 = 'Assign Sound to footswitch C. Use scrollbar & touch screen.'
prompt20 = 'Use scrollbar and touch list to select Song memory slot.'  #Save sound or Save song.
prompt21 = 'Change Sound.'
prompt22 = 'Change Song.'
prompt23 = 'Set all front panel knobs and buttons below for this Sound. \nNow press "Save to Memory" button.'
prompt24 = 'Song updated to memory'
prompt25 = 'MANUAL CONTROL'
prompt26 = 'Use controls, footswitches or the touch screen below to change \ntone settings.'
prompt27 = '\u2699 SETTINGS'
prompt28 = 'Use keyboard to enter/edit name.'

################################ program starts here  #####################################

#neonsplash()   #####Put this back for official running.

#####Start in Home (Manual Play) mode.  3 other modes are possible, each with it's own controlling
#####screen setup code.  All are based on the win window but other windows are opened for listpicks.
#####Use Frames and destroy() frame to avoid leftover graphics when switching modes?
###############Each screen type is linked to a module which is triggered by a button command:
#### home, create, createsound, createsong, options
#### the base window 'win' is opened outside of the other screen setups for easy reference.

if __name__ == "__main__":
    win=Tk()
    win.geometry('800x480+0+0')
    #%('800','480','0','0'))
    win.configure(bg=paleGreen)
    win.wm_attributes('-type', 'splash')
    win.overrideredirect(False)   #####Put this back to True for official running.
    win.bind('<Any-KeyPress>', lambda e:win.destroy())

    #Setup all frames/buttons and use "raise frame" to switch among them.
    #Frames:  Sounds, Songs, Save Song, Options

    #############################  Home screen construct ########################################

    homeframe=Frame(win,height=480,width=800,bg=lightGrey,bd=4,relief=RAISED)
    headingOutline=Canvas(homeframe,bg=white,height=60,width=370)   #border for Neon/Fastone.  No fill.
    headingOutline.create_rectangle(00,00,370,60, outline=black, width=4,fill='')
    headingOutline.place(x=212,y=40)
    labelHome1 = Label(headingOutline,font=('Nickainley',32, "bold"), bd=0,text='Neon',bg=white,fg=hotPink,activebackground=buttonGrey,activeforeground=brightRed)

    labelHome2 = Label(headingOutline,font=('Arial Unicode MS',24,'bold italic'), bd=0, text='Fastone',bg=white,fg=black,activebackground=buttonGrey,activeforeground=black)
    #labelHome3 = Label(homeframe, text='Home\nScreen', font=('Arial Unicode MS',20,'bold'),relief=RAISED,bg=brightGreen,fg=black)
    #labelHome3.place(x=640,y=20,height=80, width= 120)
    buttonHome3 = Button(homeframe, text=('Play, Modify, or Create Sounds'),bd=4,relief=RAISED,command=home2Pressed,font=('Arial Unicode MS',20,'bold'),bg=paleYellow,fg=black,activebackground=buttonGrey,activeforeground=black)
    buttonHome4 = Button(homeframe, text=('Play, Modify, or Create Songs'), bd=4,relief=RAISED,command=home3Pressed,font=('Arial Unicode MS',20,'bold'),bg=paleGreen,fg=black,activebackground=buttonGrey,activeforeground=black)
    #buttonHome6 = Button(homeframe, text=('Create or Modify Sound'),bd=4,relief=RAISED,command=home4Pressed,font=('Arial Unicode MS',20,'bold'), bg=darkerYellow,fg=black,activebackground=buttonGrey,activeforeground=black)
    #buttonHome5 = Button(homeframe, text=('Create or Modify Song'),bd=4,relief=RAISED,command=home5Pressed,font=('Arial Unicode MS',20,'bold'), bg=darkerGreen,fg=black,activebackground=buttonGrey,activeforeground=black)
    buttonHome2 = Button(homeframe, text=('Manual Control'),bd=4,relief=RAISED,command=showmanualwindow,font=('Arial Unicode MS',20,'bold'), bg=paleBlue,fg=black,activebackground=buttonGrey,activeforeground=black)
    buttonHome7 = Button(homeframe, text=('\u2699 Settings'),bd=4,relief=RAISED,command=home7Pressed,font=('Arial Unicode MS',20,'bold'), bg=buttonGrey,fg=black,activebackground=buttonGrey,activeforeground=black)



    labelHome1.place(x=28, y=10, height=38, width = 160)
    labelHome2.place(x=175, y=10, height=38, width = 180)
    buttonHome2.place(x=190, y=140, height=65, width = 420)
    buttonHome3.place(x=190, y=220, height=65, width = 420)
    buttonHome4.place(x=190, y=300, height=65, width = 420)
    #buttonHome5.place(x=200, y=285, height=55, width = 400)
    #buttonHome6.place(x=200, y=335, height=55, width = 400)
    buttonHome7.place(x=190, y=380, height=65, width = 420)

    ################################ Manual Play frame construct ###############################################

    manualframe=Frame(win,height=480,width=800,bg=paleBlue)  #this is the top manual window

    #manualEntry=Entry(manualframe,insertontime=0,bg=buttonGrey,font=('Arial Unicode MS',24, 'bold'),bd=3)  #hide blinking cursor except during editing.
    #soundEntry.insert(0,str(soundtemp.number)+' '+soundtemp.name)   #fix numbering to start at "1"  !!
    #manualEntry.place(x=5, y=50, width=660, height=65)
    #manualEntry.bind('<Button-1>', entryboxPressed)
    #label for prompts at the top
    labelmanualPrompt = Label(manualframe, fg=black,text=prompt25,bg=lightGrey, borderwidth=3, relief='solid',anchor = 'center',font=('Arial Unicode MS' ,16,'bold'))
    labelmanualPrompt.place(x=7, y=10,width=230, height=40)
    labelmanualPrompt1=Label(manualframe, fg=black,text=prompt1,bg=paleBlue, anchor = "w",justify=LEFT,font=('Arial Unicode MS' ,16,'bold'))
    #labelmanualPrompt1.place(x=184, y=10,width=636, height=40)
    labelmanualPrompt2=Label(manualframe, fg=black,text=prompt26,bg=paleBlue,anchor='w',justify=LEFT,font=('Arial Unicode MS',16,'bold'))
        #label for prompts at mid-screen
    labelmanualPrompt2.place(x=10, y=130,width=790, height=60)
        #Soundframe buttons:
    footswitchframe=Frame(manualframe,height=284,width=536,bg=black,bd=0,relief=RAISED)  #footswitch button frame
    footswitchframe.place(x=5,y=194)
    buttonFS1manual = Button(manualframe, text=('\nClean\nMode'),anchor="n",bd=4,relief=RAISED,command=FS1Pressed, font=('Arial Unicode MS',20,'bold'), bg=darkGreen,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonFS2manual = Button(manualframe,text=('\nCrunch\nMode'), anchor="n",bd=4,relief=RAISED,command=FS2Pressed,font=('Arial Unicode MS',20,'bold'), bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonFS3manual = Button(manualframe, wraplength=170,text=('\nFuzz\nMode'),anchor="n", bd=4,relief=RAISED,command=FS3Pressed, font=('Arial Unicode MS',20,'bold'),bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonBoostmanual = Button(manualframe, text=('Boost'), bd=4,relief=RAISED,command=boostPressed,font=('Arial Unicode MS',20,'bold'), bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonTremmanual = Button(manualframe, text=('Tremolo'),bd=4,relief=RAISED,command=tremPressed,font=('Arial Unicode MS',20,'bold'),bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonRevmanual= Button(manualframe, text=('Reverb'), bd=4,relief=RAISED,command=revPressed,font=('Arial Unicode MS',20,'bold'),bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonBrightmanual = Button(manualframe, text=('Bright'),bd=4,relief=RAISED,command=brightPressed,font=('Arial Unicode MS',20,'bold'), bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)

    buttonSaveSound = Button(manualframe,text=('Save\nAs A\nSound'), bd=4,relief=RAISED,command=saveasasound,font=('Arial Unicode MS',20,'bold'),bg=lightRed,fg=textOff,activebackground=lightRed,activeforeground=textOff)
    buttonMutemanual = Button(manualframe, text=(u'\u2716\nMute'),bd=4,relief=RAISED,command=mutePressed, font=('Arial Unicode MS',20,'bold'),bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonHomemanual = Button(manualframe, text=('Home'),bd=4,relief=RAISED,command=homePressed,font=('Arial Unicode MS',20,'bold'),bg=brightGreen,fg=textOff,activebackground=brightGreen,activeforeground=textOff)

    #setup canvas for each button so we can put a larger A,B,C symbol plus a pseudo light similar to the footswitch.
    #Needs to change color to match the background button on/off plus change the light for on/off as well.

    buttonFS1manual.place(x=8, y=316, height=158, width = 176)
    buttonFS2manual.place(x=184, y=316, height=158, width = 176)
    buttonFS3manual.place(x=360, y=316, height=158, width = 176)
    buttonBoostmanual.place(x=8, y=198, height=118, width = 176)
    buttonTremmanual.place(x=184, y=198, height=118, width = 176)
    buttonRevmanual.place(x=360, y=198, height=118, width=176)

    buttonBrightmanual.place(x=550, y=198, height=120, width=120)

    buttonSaveSound.place(x=670, y=198, height=118, width = 120)
    buttonMutemanual.place(x=550, y=316, height=158, width = 240)
    buttonHomemanual.place(x=670, y=50, height=65, width = 120)

    #Use canvas to put larger A,B,C symbols at top of the FS buttons.
    canvasFS1manual=Canvas(buttonFS1manual,width=165,height=38,bg=buttonGrey,bd=0,highlightthickness=0)
    #circleA=canvasTremManual.create_oval(15,5,40,30,width=6,fill='#55c3fa',outline='#888888')
    canvasFS1manual.create_text(2,40,anchor='sw',text=('Amp Tone A:'),font=('Arial Unicode MS',19,'bold'))
    canvasFS1manual.create_line(2,35,155,35,width=3)
    canvasFS1manual.place(x=2,y=0)
    canvasFS2manual=Canvas(buttonFS2manual,width=165,height=38,bg=buttonGrey,bd=0,highlightthickness=0)
    canvasFS2manual.create_text(2,40,anchor='sw',text=('Amp Tone B:'),font=('Arial Unicode MS',19,'bold'))
    canvasFS2manual.create_line(2,35,155,35,width=3)
    canvasFS2manual.place(x=2,y=0)
    canvasFS3manual=Canvas(buttonFS3manual,width=165,height=38,bg=buttonGrey,bd=0,highlightthickness=0)
    canvasFS3manual.create_text(2,40,anchor='sw',text=('Amp Tone C:'),font=('Arial Unicode MS',19,'bold'))
    canvasFS3manual.create_line(2,35,155,35,width=3)
    canvasFS3manual.place(x=2,y=0)


    ############################## Soundframe construct:  ########################################
    soundframe=Frame(win,height=480,width=800,bg=paleYellow)  #this is the top sound window

    soundEntry=Entry(soundframe,insertontime=0,bg=palerYellow,font=('Arial Unicode MS',24, 'bold'),bd=3)  #hide blinking cursor except during editing.
    #soundEntry.insert(0,str(soundtemp.number)+' '+soundtemp.name)   #fix numbering to start at "1"  !!
    soundEntry.place(x=5, y=50, width=540, height=65)
    soundEntry.bind('<Button-1>', entryboxPressed)
    #setup warning label for sound not saved.  Don't show it until a mod is made to a Sound.
    soundnotsaved = Label(soundEntry,bg=lightRed,text=('Changes\nnot saved'),font=('Arial Unicode MS',14, 'bold'),fg=black)

    #label for prompts at the top
    labelPrompt = Label(soundframe, fg=black,text=prompt13,bg=lightGrey, borderwidth=3, relief='solid',anchor = 'center',font=('Arial Unicode MS' ,16,'bold'))
    labelPrompt.place(x=7, y=10,width=120, height=40)
    labelPrompt1=Label(soundframe, fg=black,text=prompt1,bg=paleYellow, anchor = "w",justify=LEFT,font=('Arial Unicode MS' ,16,'bold'))
    labelPrompt1.place(x=135, y=10,width=660, height=40)
    labelPrompt2=Label(soundframe, fg=black,text=prompt9,bg=paleYellow,anchor='w',justify=LEFT,font=('Arial Unicode MS',16,'bold'))
        #label for prompts at mid-screen
    labelPrompt2.place(x=5, y=130,width=790, height=60)
        #Soundframe buttons:
    footswitchframe=Frame(soundframe,height=284,width=536,bg=black,bd=0,relief=RAISED)  #footswitch button frame
    footswitchframe.place(x=5,y=194)
    buttonFS1 = Button(soundframe, text=('\nClean\nMode'),anchor="n",bd=4,relief=RAISED,command=FS1Pressed, font=('Arial Unicode MS',20,'bold'), bg=darkGreen,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonFS2 = Button(soundframe,text=('\nCrunch\nMode'), anchor="n",bd=4,relief=RAISED,command=FS2Pressed,font=('Arial Unicode MS',20,'bold'), bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonFS3 = Button(soundframe, wraplength=170,text=('\nFuzz\nMode'),anchor="n", bd=4,relief=RAISED,command=FS3Pressed, font=('Arial Unicode MS',20,'bold'),bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonBoost = Button(soundframe, text=('Boost'), bd=4,relief=RAISED,command=boostPressed,font=('Arial Unicode MS',20,'bold'), bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonTrem = Button(soundframe, text=('Tremolo'),bd=4,relief=RAISED,command=tremPressed,font=('Arial Unicode MS',20,'bold'),bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonRev = Button(soundframe, text=('Reverb'), bd=4,relief=RAISED,command=revPressed,font=('Arial Unicode MS',20,'bold'),bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonBright = Button(soundframe, text=('Bright'),bd=4,relief=RAISED,command=brightPressed,font=('Arial Unicode MS',20,'bold'), bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)

    buttoneditname2 = Button(soundframe, text=('Edit\nName'),bd=4, relief=RAISED,command=editentryPressed, font=('Arial Unicode MS',20,'bold'),bg=paleBlue,fg=textOff,activebackground=paleBlue,activeforeground=textOff)
    buttonMute = Button(soundframe, text=(u'\u2716\nMute'),bd=4,relief=RAISED,command=mutePressed, font=('Arial Unicode MS',20,'bold'),bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonHome = Button(soundframe, text=('Home'),bd=4,relief=RAISED,command=homePressed,font=('Arial Unicode MS',20,'bold'),bg=brightGreen,fg=textOff,activebackground=brightGreen,activeforeground=textOff)
    buttonInstantSave=Button(soundframe, text =('Save\nChanges'),bd=4,relief=RAISED,command=updatesoundPressed,font=('Arial Unicode MS',20,'bold'),bg=lightRed,fg=textOff,activebackground=lightRed,activeforeground=textOff)


    buttonFS1.place(x=8, y=316, height=158, width = 176)
    buttonFS2.place(x=184, y=316, height=158, width = 176)
    buttonFS3.place(x=360, y=316, height=158, width = 176)
    #buttonFS4.place(x=594, y=350, height=100,width=184)
    buttonBoost.place(x=8, y=198, height=118, width = 176)
    buttonTrem.place(x=184, y=198, height=118, width = 176)
    buttonRev.place(x=360, y=198, height=118, width=176)

    buttonBright.place(x=550, y=198, height=120, width=120)
    buttonInstantSave.place(x=670, y=198, height=118, width=120)
    buttoneditname2.place(x=550, y=45, height=75, width=120)
    buttonMute.place(x=550, y=316, height=158, width = 240)
    buttonHome.place(x=670, y=45, height=75, width = 120)

    #Use canvas to put larger A,B,C symbols at top of the FS buttons.
    canvasFS1=Canvas(buttonFS1,width=165,height=38,bg=buttonGrey,bd=0,highlightthickness=0)
    #circleA=canvasTremManual.create_oval(15,5,40,30,width=6,fill='#55c3fa',outline='#888888')
    canvasFS1.create_text(2,40,anchor='sw',text=('Amp Tone A:'),font=('Arial Unicode MS',19,'bold'))
    canvasFS1.create_line(2,35,155,35,width=3)
    canvasFS1.place(x=2,y=0)
    canvasFS2=Canvas(buttonFS2,width=165,height=38,bg=buttonGrey,bd=0,highlightthickness=0)
    canvasFS2.create_text(2,40,anchor='sw',text=('Amp Tone B:'),font=('Arial Unicode MS',19,'bold'))
    canvasFS2.create_line(2,35,155,35,width=3)
    canvasFS2.place(x=2,y=0)
    canvasFS3=Canvas(buttonFS3,width=165,height=38,bg=buttonGrey,bd=0,highlightthickness=0)
    canvasFS3.create_text(2,40,anchor='sw',text=('Amp Tone C:'),font=('Arial Unicode MS',19,'bold'))
    canvasFS3.create_line(2,35,155,35,width=3)
    canvasFS3.place(x=2,y=0)


    ################################# songframe construct

    buttonfont = font.Font(family="Arial Narrow", size=24, weight="bold")

    songframe=Frame(win,height=480,width=800,bg=paleGreen)  #this is the top sound window
    songEntry=Entry(songframe,insertontime=0,bd=3, bg=palerYellow,font=('Arial Unicode MS',24, 'bold'))  #hide blinking cursor
    #songEntry.insert(0,str(songtemp.number)+' '+songtemp.name)   #fix numbering to start at "1"  !!
    songEntry.place(x=5, y=50, width=540, height=65)
    songEntry.bind('<Button-1>', entryboxPressed)
    #setup warning label for sound not saved.  Don't show it until a mod is made to a Sound.
    songnotsaved = Label(songEntry,bg=lightRed,text=('Changes\nnot saved'),font=('Arial Unicode MS',14, 'bold'),fg=black)


    #label for prompts at the top
    labelPromptSong = Label(songframe, fg=black,text=prompt15,bg=lightGrey, borderwidth=3, relief='solid',anchor = 'center',font=('Arial Unicode MS' ,16,'bold'))
    labelPromptSong.place(x=7, y=10,width=130, height=40)
    labelPromptSong1 = Label(songframe, fg=black,text=prompt11,bg=paleGreen, anchor = "w",justify=LEFT,font=('Arial Unicode MS' ,16,'bold'))
    labelPromptSong1.place(x=165, y=10,width=635, height=40)
    labelPromptSong2=Label(songframe, fg=black,text=prompt8,bg=paleGreen,anchor='w',justify=LEFT,font=('Arial Unicode MS',16,'bold'))
        #label for prompts at mid-screen
    labelPromptSong2.place(x=5, y=115,width=790, height=80)
        #Songframe buttons:
    footswitchframeSong=Frame(songframe,height=284,width=536,bg=black,bd=0,relief=RAISED)
    footswitchframeSong.place(x=5,y=194)


    buttonFS1Song = Button(songframe, wraplength=170,text=('\n'+soundlist[songtemp.footswitch[1]].name),anchor="n", bd=4,relief=RAISED, font=('Arial Unicode MS',20,'bold'),bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonFS1Song.bind('<Button-1>',timer1start)
    buttonFS1Song.bind('<ButtonRelease-1>',timer1cancel)
    buttonFS2Song = Button(songframe, wraplength=170,text=('\n'+soundlist[songtemp.footswitch[2]].name), anchor="n",bd=4,relief=RAISED,font=('Arial Unicode MS',20,'bold'), bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonFS2Song.bind('<Button-1>',timer2start)
    buttonFS2Song.bind('<ButtonRelease-1>',timer2cancel)
    buttonFS3Song = Button(songframe,  wraplength=170,text=('\n'+soundlist[songtemp.footswitch[3]].name),anchor="n", bd=4,relief=RAISED, font=('Arial Unicode MS',20,'bold'),bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonFS3Song.bind('<Button-1>',timer3start)
    buttonFS3Song.bind('<ButtonRelease-1>',timer3cancel)

    buttonBoostSong = Button(songframe, text=('Boost'), bd=4,relief=RAISED,command=boostPressed,font=('Arial Unicode MS',20,'bold'), bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonTremSong = Button(songframe, text=('Tremolo'),bd=4,relief=RAISED,command=tremPressed,font=('Arial Unicode MS',20,'bold'),bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonRevSong = Button(songframe, text=('Reverb'), bd=4,relief=RAISED,command=revPressed,font=('Arial Unicode MS',20,'bold'),bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonBrightSong = Button(songframe, text=('Bright'),bd=4,relief=RAISED,command=brightPressed,font=('Arial Unicode MS',20,'bold'), bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)

    buttonMuteSong = Button(songframe, text=(u'\u2716\nMute'),bd=4,relief=RAISED,command=mutePressed, font=('Arial Unicode MS',20,'bold'),bg=buttonGrey,fg=textOff,activebackground=buttonGrey,activeforeground=textOff)
    buttonHomeSong = Button(songframe, text=('Home'),bd=4,relief=RAISED,command=homePressed,font=('Arial Unicode MS',20,'bold'),bg=brightGreen,fg=textOff,activebackground=brightGreen,activeforeground=textOff)
    buttongotomodifysong=Button(songframe, text =('Save\nChanges'),bd=4,relief=RAISED,command=updatesongPressed,font=('Arial Unicode MS',20,'bold'),bg=lightRed,fg=textOff,activebackground=lightRed,activeforeground=textOff)

    buttongotomodifysong.place(x=670, y=198, height=118, width=120)
    buttonFS1Song.place(x=8, y=316, height=158, width = 176)
    buttonFS2Song.place(x=184, y=316, height=158, width = 176)
    buttonFS3Song.place(x=360, y=316, height=158, width = 176)
    buttonBoostSong.place(x=8, y=198, height=118, width = 176)
    buttonTremSong.place(x=184, y=198, height=118, width = 176)
    buttonRevSong.place(x=360, y=198, height=118, width=176)
    buttonBrightSong.place(x=550, y=198, height=120, width=120)
    buttoneditnameSong = Button(songframe, text=('Edit\nName'),bd=4, relief=RAISED,command=editentryPressed, font=('Arial Unicode MS',20,'bold'),bg=paleBlue,fg=textOff,activebackground=paleBlue,activeforeground=textOff)

    buttonMuteSong.place(x=550, y=316, height=158, width = 240)
    buttonHomeSong.place(x=670, y=45, height=75, width = 120)
    buttoneditnameSong.place(x=550,y=45,height=75, width=120)

    #Use canvas to put larger A,B,C symbols at top of the FS buttons.
    canvasFS1Song=Canvas(buttonFS1Song,width=165,height=38,bg=buttonGrey,bd=0,highlightthickness=0)
    #circleA=canvasTremManual.create_oval(15,5,40,30,width=6,fill='#55c3fa',outline='#888888')
    canvasFS1Song.create_text(20,40,anchor='sw',text=('Sound A:'),font=('Arial Unicode MS',20,'bold'))
    canvasFS1Song.create_line(20,35,135,35,width=3)
    canvasFS1Song.place(x=0,y=0)
    canvasFS2Song=Canvas(buttonFS2Song,width=165,height=38,bg=buttonGrey,bd=0,highlightthickness=0)
    canvasFS2Song.create_text(20,40,anchor='sw',text=('Sound B:'),font=('Arial Unicode MS',20,'bold'))
    canvasFS2Song.create_line(20,35,135,35,width=3)
    canvasFS2Song.place(x=0,y=0)
    canvasFS3Song=Canvas(buttonFS3Song,width=165,height=38,bg=buttonGrey,bd=0,highlightthickness=0)
    canvasFS3Song.create_text(20,40,anchor='sw',text=('Sound C:'),font=('Arial Unicode MS',20,'bold'))
    canvasFS3Song.create_line(20,35,135,35,width=3)
    canvasFS3Song.place(x=0,y=0)


    ############################## Optionsframe construct:

    optionsframe=Frame(win,height=480,width=800,bg=lightGrey,bd=4,relief=RAISED)

    #label for prompts at the top

    buttonHomeOptions = Button(optionsframe, text=('Home'),bd=4,relief=RAISED,command=homePressed,font=('Arial Unicode MS',20,'bold'),bg=brightGreen,fg=textOff,activebackground=brightGreen,activeforeground=textOff)
    buttonHomeOptions.place(x=670, y=45, height=75, width = 120)

    labelOption1 = Label(optionsframe,font=('Arial Unicode MS',20,'bold'), bg=palerBlue,fg=black,activebackground=palerBlue,activeforeground=black)
    labeloptionPrompt = Label(optionsframe, fg=black,text=prompt27,bg=lightGrey, borderwidth=3, relief='solid',anchor = 'center',font=('Arial Unicode MS' ,16,'bold'))
    labeloptionPrompt.place(x=7, y=10,width=160, height=40)

    versionfile = open('/home/pi/GuitarAmpSoftware/Fastone1023.py', 'r')
    versionnumber=versionfile.readline()    # get first line in the file.  Has the version number but starts with #.

    vlabel='Fastone version: v'+ versionnumber[1:5]        #get characters 2-5, the version number after the #.  This is a string!
    labelOption1.config(text=vlabel)  #show version number on the button.
    versionfile.close()     #close the file



    buttonOption2 = Button(optionsframe, text=('Arrange Sound List'),bd=4,relief=RAISED,command=option2Pressed,font=('Arial Unicode MS',20,'bold'),bg=buttonGrey,fg=black,activebackground=buttonGrey,activeforeground=black)
    buttonOption3 = Button(optionsframe, text=('Arrange Song List'), bd=4,relief=RAISED,command=option3Pressed,font=('Arial Unicode MS',20,'bold'),bg=buttonGrey,fg=black,activebackground=buttonGrey,activeforeground=black)
    buttonOption4 = Button(optionsframe, text=('Startup Options'),bd=4,relief=RAISED,command=option4Pressed,font=('Arial Unicode MS',20,'bold'), bg=buttonGrey,fg=black,activebackground=buttonGrey,activeforeground=black)
    buttonOption5 = Button(optionsframe, text=('Update Software from USB stick'),bd=4,relief=RAISED,command=option5Pressed,font=('Arial Unicode MS',20,'bold'), bg=buttonGrey,fg=black,activebackground=buttonGrey,activeforeground=black)

    labelOption1.place(x=160, y=60, height=50, width = 450)
    buttonOption2.place(x=160, y=190, height=65, width = 450)
    buttonOption3.place(x=160, y=255, height=65, width = 450)
    buttonOption4.place(x=160, y=320, height=65, width = 450)
    buttonOption5.place(x=160, y=125, height=65, width = 450)

    ############################## Option5frame construct:  for software update


    option5frame=Frame(win,height=480,width=800,bg=lightGrey)
    option5frame.place(x=0,y=0)
    buttonupdate = Button(option5frame, text="Touch Here to Update Software",command=softwareupdate,relief=RAISED,bd=4,fg=black,bg=paleGreen, font=('Arial Unicode MS' ,20,'bold'))
    buttonupdate.place(x=80, y=35, width=540, height=65)
    option4Symbol1 = Label(option5frame, text='\u2B24',relief=RAISED,bd=0,fg=black,bg=palerBlue, font=('Arial Unicode MS' ,20,'bold'))
    option4Prompt1 = Label(option5frame, text='  Looking for USB stick.',anchor='w',relief=RAISED,bd=0,fg=black,bg=palerBlue, font=('Arial Unicode MS' ,20,'bold'))
    option4Symbol1.place(x=90, y=120,width=60, height=40)
    option4Prompt1.place(x=170, y=120,width=550, height=40)
    option4Symbol2 = Label(option5frame, text='\u2B24',relief=RAISED,bd=0,fg=black,bg=palerBlue, font=('Arial Unicode MS' ,20,'bold'))
    option4Prompt2 = Label(option5frame, text='  Checking for newer version.',anchor='w',relief=RAISED,bd=0,fg=black,bg=palerBlue, font=('Arial Unicode MS' ,20,'bold'))
    option4Symbol2.place(x=90, y=170,width=60, height=40)
    option4Prompt2.place(x=170, y=170,width=550, height=40)
    option4Symbol3 = Label(option5frame, text='\u2B24',relief=RAISED,bd=0,fg=black,bg=palerBlue, font=('Arial Unicode MS' ,20,'bold'))
    option4Prompt3 = Label(option5frame, text='  Copying files.',anchor='w',relief=RAISED,bd=0,fg=black,bg=palerBlue, font=('Arial Unicode MS' ,20,'bold'))
    option4Symbol3.place(x=90, y=220,width=60, height=40)
    option4Prompt3.place(x=170, y=220,width=550, height=40)
    option4Symbol4 = Label(option5frame, text='\u2B24',relief=RAISED,bd=0,fg=black,bg=palerBlue, font=('Arial Unicode MS' ,20,'bold'))
    option4Prompt4 = Label(option5frame, text='  Update success!',anchor='w',relief=RAISED,bd=0,fg=black,bg=palerBlue, font=('Arial Unicode MS' ,20,'bold'))
    option4Symbol4.place(x=90, y=270,width=60, height=40)
    option4Prompt4.place(x=170, y=270,width=550, height=40)
    option4Prompt5 = Label(option5frame,wraplength=500,relief=RAISED,bd=0,fg=black,bg=lightRed, font=('Arial Unicode MS' ,20,'bold'))


    buttoncancel = Button(option5frame, text=('Back\n\u27A8'),bd=4,relief=RAISED,command=softwareupdatecancel,font=('Arial Unicode MS' ,20,'bold'), bg=lightRed,fg=black,activebackground=buttonGrey,activeforeground=textBright)
    buttoncancel.place(x=690,y=15, height=100, width=100)

    optionsframe.place(x=0,y=0)    #put these on first so the home frame ends up on top (is done last).

    songframe.place(x=0,y=0)
    soundframe.place(x=0,y=0)

    manualframe.place(x=0,y=0)
    homeframe.place(x=0,y=0)

    ######################Now initialize the first screen based on the previous shutdownstate.

    #soundframe.tkraise()
    #Recall mode and settings from previous shutdown.
    #playmode = shutdownstate.playmode2    #restore playmode from previous shutdown or initial setup above
    #This will be used as the indicator of which 'frame' to show at startup.  This is set up at the very end of the program.
    #soundtemp=soundlist[shutdownstate.soundvalues]
    #songtemp=songlist[shutdownstate.songvalues]
    #fsactive=shutdownstate.fsactive
    print('startup',playmode, soundtemp.tonemode, soundtemp.name,songtemp.name,soundtemp.trem,soundtemp.rev,soundtemp.bright,soundtemp.PAB,shutdownstate.fsactive2,shutdownstate.soundold)


    if   (playmode=='home'): homePressed()
    elif (playmode=='playsound'):showsoundwindow()
    elif (playmode=='playsong'): showsongwindow(fsactive)
    elif (playmode=='manual'): showmanualwindow()
    elif (playmode=='options'): optionsframe.tkraise()
    #win.resizable(False,False)
    SerialReaderProtocolRaw.tk_listener = win
    #######this works but never ends.
    runtimer=True

    #Thread(target=startFSTimer).start()   #start repeating timer loop for FS
    Thread(target=PromptTimer).start()    #start timer for flashing prompts. 

    reader=ReaderThread(ser, SerialReaderProtocolRaw)  #start RX read loop for input from FS.
    reader.start()

    #w = Spinbox(win, from_=0, to=50, font=font.Font(family='Helvetica', size=24, weight='bold'))
    #w.pack()
    sendsoundstatebyte()        #initialize FS & MB with last settings at shutdown.
    mainloop()

    runtimer=False   #stop timer for FS messages after main window is closed.
