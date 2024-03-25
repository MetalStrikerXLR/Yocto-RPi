
from tkinter import *
import time
from PIL import Image, ImageTk

def neonsplash(window):
#this code is for startup only and run just once
#    splash = Tk()
    splashframe=Frame(window,height=480,width=800,bg="#000000",bd=0)
    splashframe.place(x=0,y=0)
 #   splash.geometry("800x480+0+0")  #place the window at 0,0 for big screen use, too.
 #     splash.overrideredirect(False)
 #     splash.wm_attributes('-type', 'splash')  #prevents top bar on window without locking up the whole computer!
    canvas=Canvas(splashframe,width=800, height=480,bg="#000000")
    canvas.pack()

    imgNeon=Image.open('/home/pi/GuitarAmpSoftware/NeonInk6.2.png')

    imgNeonA=imgNeon  #must use a copy because alpha overwrites the specified file.
    canvas.update()
    #Note: Don't meed to save the changing alpha image in a file!  Just use as is imgNeonB.

    for j in range (75):
        imgNeonA.putalpha(j*3+30)  #adjust transparency.  0 to 256. 0is
     #   imgNeonA.save('/home/pi/GuitarAmpSoftware/NeonInk6.2Alpha.png')
        imgNeonB=ImageTk.PhotoImage(image=imgNeonA)
     #   imgNeonB=ImageTk.PhotoImage(Image.open('/home/pi/GuitarAmpSoftware/NeonInk6.2Alpha.png'))
        showNeon=canvas.create_image(140,25,anchor=NW,image=imgNeonB)
        splashframe.update()
        time.sleep(.02)

    time.sleep(1.5)
    imgFastone=ImageTk.PhotoImage(Image.open('/home/pi/GuitarAmpSoftware/FastoneLogo3.jpg'))
    showFastone=canvas.create_image(-90,275,anchor=NW,image=imgFastone)
    canvas.update()
    time.sleep(3)
    canvas.destroy()
    splashframe.destroy()
