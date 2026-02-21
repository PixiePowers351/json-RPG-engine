import time
import os
from colorama import Fore,Style,Back #used for colors
import keyboard
import json
import random

os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide" #hide pygame intro message
import pygame

script = open("boot.json") #open dialogue file (this is the main default file)
script = json.load(script) #load the file as a json / dictionary

scriptPointer = 1 #points to current position in script / starts from 1

defaultScript = {"text":"","delayChar": "/","nextType":"dialogue","timer":0, "loop":-1,"option":"play","delay":[0,0.09]} #all default options - have to make a json storing these stuff later
event = "dialogue" #type of event next
position = 0 #position in choice

output = "" #the output buffer to store everything displayed

pygame.mixer.pre_init(44100, -16, 2, 2048) #initialise music parameters
pygame.init()
pygame.mixer.init()
musicChannel = [0,0,0,0,0] #music channel buffers, 0 if it is free, name of music file if not played

def dialogue(textMap):
    global output
    """Displays dialogue with text delay"""
    text = textMap["text"] #text to display
    delay = textMap["delay"] #delay for text
    delayChar = textMap["delayChar"] #what character signals when to switch delays

    #replace color maps with correct colorama parameter
    #dialogue user highlighting
    #style.reset_all makes sure old effect below has no effect on top effect
    if ":" in text:
        text = f"{Style.RESET_ALL}{Style.BRIGHT}{text.split(':')[0]}:{Style.RESET_ALL}{'/' if delayChar not in text else ''}" + "".join(text.split(":")[1:]) 
    
    #dim brackets
    text = text.replace("(",f"{Style.DIM}(")
    text = text.replace(")",f"){Style.RESET_ALL}")

    #hackertext
    text = text.replace("*[",f"{Fore.GREEN}")
    text = text.replace("]*",f"{Style.RESET_ALL}")

    delaySwitch = 0 #shows index of delay array it is on right now
    x = 0 #shows text print position

    while x < len(text):
        if text[x] == delayChar: #switch delay
            delaySwitch += 1

        else:
            if delay[delaySwitch] == 0: #if no delay: prints it together
                buffer = text.split(delayChar)[delaySwitch] 
                output += buffer #output shows all of the content
                x += len(buffer)
                delaySwitch += 1 #switch to new delay for next string

            else:
                output += text[x] #add text to output buffer

            os.system('cls') #print output buffer
            print(output)
            if not keyboard.is_pressed("shift"): #if keyboard shift is pressed, dialogue is skipped.
                time.sleep(delay[delaySwitch]) #pause for delay effect
    
        x += 1 #next character

    output += "\n" #add a new line
    
def choose(options):
    global position
    global scriptPointer
    """Goes through list of choices and picks one - also deals with input"""

    highlight = f"{Fore.CYAN}{Back.WHITE}" #color selected option is highlighted
    position = 0 #index of currently selected object
    movement = True #checks if a key is pressed, so display is updated

    if options[position]["timer"] > 0: #timer delay setting
        timeToChoose = options[position]["timer"]
    else:
        timeToChoose = 99999 #this is infinite setting
    
    timer = time.time() #timer
    while True:
        if movement == True: #check if any movement occured
            os.system('cls')
            print(output) #prints anything displayed before

            for x in range(len(options)): #prints all options
                if x == position: #highlight selected option
                    print(f"{highlight}{options[x]['preview']}{Style.RESET_ALL}")
                else:
                    print(options[x]["preview"])

            time.sleep(0.2) #pause to prevent accidental quick movement

        movement = False

        if keyboard.is_pressed("up") and position > 0: #position move up
            position -= 1
            movement = True

        if keyboard.is_pressed("down") and position < len(options)-1: #position moved down
            position += 1
            movement = True
        
        if keyboard.is_pressed("enter") or (timeToChoose != 99999 and time.time() - timer > timeToChoose): #option selected or timer runs out
            break

    dialogue(options[position]) #print out selected option
    scriptPointer = scriptPointer[position] #switch script pointer to choice
    position = 0

def music(parameters):
    #check if played before
    if parameters["file"] in musicChannel:
        channel = musicChannel.index(parameters["file"])
    else:
        #check for free channel
        channel = musicChannel.index(0)
        musicChannel[channel] = parameters["file"]

    if script[scriptPointer - 1]["option"] == "play":
        pygame.mixer.Channel(channel).play(pygame.mixer.Sound(musicChannel[channel]), parameters["loop"])

    elif script[scriptPointer - 1]["option"] == "pause":
        pygame.mixer.Channel(channel).pause()

    elif script[scriptPointer - 1]["option"] == "stop":
        pygame.mixer.Channel(channel).stop()
        musicChannel[channel] = 0

    elif script[scriptPointer - 1]["option"] == "fadeout":
        pygame.mixer.Channel(channel).fadeout(0.5)
        musicChannel[channel] = 0

def corrupt(text, duration):
    colorBoxes = [
        [Fore.RED, Fore.BLACK, Fore.BLUE, Fore.CYAN,Fore.GREEN, Fore.LIGHTBLACK_EX, Fore.LIGHTBLUE_EX, Fore.LIGHTCYAN_EX, Fore.LIGHTGREEN_EX, Fore.LIGHTMAGENTA_EX, Fore.LIGHTRED_EX, Fore.LIGHTWHITE_EX, Fore.LIGHTYELLOW_EX, Fore.WHITE, Fore.YELLOW, Fore.GREEN, Fore.CYAN, Fore.MAGENTA],
        [Back.RED, Back.BLACK, Back.BLUE, Back.CYAN,Back.GREEN, Back.LIGHTBLACK_EX, Back.LIGHTBLUE_EX, Back.LIGHTCYAN_EX, Back.LIGHTGREEN_EX, Back.LIGHTMAGENTA_EX, Back.LIGHTRED_EX, Back.LIGHTWHITE_EX, Back.LIGHTYELLOW_EX, Back.WHITE, Back.YELLOW, Back.GREEN, Back.CYAN, Back.MAGENTA],
        [Style.BRIGHT,Style.DIM,Style.NORMAL]] #list of all possible randomisations on characters when screen is corrupted

    os.system("cls") #clear screen
    col = [["",""] for x in range(len(text))] #holds all modifications to output text (1st is fore color, 2nd is background)
    timer = time.time() #stores time

    while True:
        for z in range(len(col[0])): #modifies color of character
            if random.random() > 0.5: #randomisation chance - 1 is most ransom, 0 means no changes occur usually
                col[random.randint(0,len(text)-1)][z] = colorBoxes[z][random.randint(0,len(colorBoxes[z])-1)]
        
        if random.random() > 0.5: #swap text - this usually wont lead to control character sthat crash terminal..... as far as i hope
            text = list(text)
            text[random.randint(0,len(text)-1)] = chr(random.randint(160,13312))
            text = "".join(text)
        
        if time.time()- timer > duration:
            break

        textModified = "".join(["".join(col[x][y] for y in range(len(col[0]))) + text[x] + Style.RESET_ALL for x in range(len(text))]) 
        print(textModified) #print modified text
        
        os.system('cls')

while True:
    if event == "choose":
        defaultScript["next"] = min(scriptPointer) + len(scriptPointer) #default next will be after the options

        #add default values if missing
        for z in scriptPointer: 
            for x in defaultScript.keys():
                if x not in script[z-1].keys():
                    script[z-1][x] = defaultScript[x]

            if "preview" not in script[z-1].keys(): #adds a default preview by removing username
                script[z-1]["preview"] = "".join(script[z-1]["text"].split(":")[1:]).replace(script[z-1]["delayChar"],"")[1:]


    elif event != "end": #for all other event defaults - since if event is end the script pointer will be the next file, it will lead to errors
        defaultScript["next"] = scriptPointer + 1

        #add default values if missing
        for x in defaultScript.keys():
            if x not in script[scriptPointer-1].keys():
                script[scriptPointer-1][x] = defaultScript[x]

    if event == "dialogue":
        dialogue(script[scriptPointer-1]) #run dialogue

    elif event == "choose":              
        choose([script[x-1] for x in scriptPointer])  #run choices

    elif event == "music":
        music(script[scriptPointer - 1]) #run music

    elif event == "corrupt":
        corrupt(output,script[scriptPointer -1]["delay"][0]) #run corrupt effect

    if event != "end":
        event = script[scriptPointer - 1]["nextType"] #get next event type
        delay = script[scriptPointer - 1]["delay"]
        scriptPointer = script[scriptPointer - 1]["next"] #get next script pointer / list pointer's if event is choose
    else: #if event is end
        time.sleep(delay[0]) #halt for a bit according to last parameters
        for x in range(5): #delete all music in channels
            if musicChannel[x] != 0:
                pygame.mixer.Channel(x).fadeout(1)
                musicChannel[x] = 0
        
        script = open(scriptPointer) #open dialogue file
        script = json.load(script) #load the file as a json / dictionary

        event = "dialogue"
        scriptPointer = 1 #points to current position in script / starts from 1
        output = ""