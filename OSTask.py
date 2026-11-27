#OSTask - Created by Kaia Aydelotte, 09.03.26
#Class designed to handle differences in operating systems
#Last updated 11.22.26

import os           #General operating-system functions
from pathlib import Path
import platform     #Detects current system OS
#[
import sys
sys.path.insert(0, str(Path.home() / ".local/lib/pywinctl-packages"))
import pywinctl as pwc
#]
import subprocess   #Launches/interacts with other programs
import time
from tkinter import filedialog
import webbrowser


class OSTask:
    def __init__(self):
        self.os = platform.system()
        self.file = None                #The libreOffice file.
        self.browser = None             #the Ellipsus link.

    def openFile(self, filename):
        """Function designed to open files"""  
        if self.os == "Windows":
            os.startfile(filename)
        elif self.os == "Linux":
            subprocess.Popen(["libreoffice", filename])
        else:
            raise OSError("Unsupported operating system")

    def fileExplorer(self):
        """Function designed to use and handle the file explorer"""
        if self.os == "Windows":
            filename = filedialog.askopenfilename(       #open file window for user to browse files, copy file path of selected file
                title = "Choose Document  (.odt, .docx)", #...title the file selection window...
                initialdir = Path.home(),                #...open the window to "Home"...
                filetypes = [                            #...and restrict possible filetypes to .odt and .docx
                ("LibreOffice Doc",
                 "*.odt *.docx"),
                ("All files",                        #...Still show all files though (* means "anything before this")
                 "*.*")
            ]
        )
        elif self.os == "Linux":
            result = subprocess.run(
            [
                "zenity",
                "--file-selection",
                "--title=Choose Document (.odt, .docx)",
                f"--filename={Path.home()}/",
                "--file-filter=LibreOffice documents | *.odt *.docx",
                "--file-filter=All files | *"
            ],
            capture_output=True,
            text=True
            )

            if result.returncode == 0:
                filename = result.stdout.strip()
            else:
                filename = ""

        return filename

    def launchLibreOffice(self, filename, updateStatus, safeSleep):
        """Launches the selected LibreOffice document the first time
           Also saves the path reference."""

        updateStatus("Launching LibreOffice document...") #tell user the file is being launched...
        self.openFile(filename)                           #then launch the right LibreOffice file

        docTitle = Path(filename).stem.lower()            #Now, extract just the document title from the file name, for identification
        timeout = time.monotonic() + 30                   #sets timeout to current time plus thirty seconds

        while time.monotonic() < timeout:                 #While time is less than the timeout deadline...
            matches = [                                       #create a list
                window for window in pwc.getAllWindows()      #examining each window individually, look at all open windows...
                if docTitle in window.title.lower()           #...if the docTitle matches a window, put it on the list
            ]
            if len(matches) == 1:                             #If there is only one match on the list...
                self.file = matches[0]                        #...save that match to the OSTask instance - we'll remember it for later
                return safeSleep(5)                           #...then end function, pausing five seconds for Automaton to catch up
            if len(matches) > 1:                              #If there are multiple matches on the list...
                raise Exception("Multiple documents found.")  #...raise an error and say so

            safeSleep(.25)                                    #Pause the loop a quarter second, so while loop doesn't run into oblivion...
        raise TimeoutError("File window not found.")      #if we got to here... its because LibreOffice didn't respond in the thirty seconds. 


    def launchEllipsus(self, url, updateStatus, safeSleep):
        """
        Initializes the specified Ellipsus document in the default browser
        the first time.
        (The user must already be signed into Ellipsus in that browser.)
        """
        updateStatus("Initializing Ellipsus document...") #display message that program is opening Ellipsus doc the first time...
        webbrowser.open(url)                              #...then open Ellipsus doc from the URL
        timeout = time.monotonic() + 30                   #Now set a time limit; this is how long we are willing to wait for the window to load

        initialTitle = pwc.getActiveWindow().title        #And - capture the original title

        while time.monotonic() < timeout:                 #While we are still under the time limit...
            windowTitle = pwc.getActiveWindow()           #get the Active window and store it in a variable. This will be your browser window, we just opened it
            print(windowTitle.title)
            if windowTitle.title != initialTitle and "ellipsus" in windowTitle.title.lower():   #if the link has finished loading, and we have the word Ellipsus in the title...
                self.browser = windowTitle                #...set our browser title reference to the window title...
                break                                     #...and exit function
            safeSleep(.25)                                #Otherwise, wait a quarter second and keep iterating
        raise TimeoutError("Browser window not found.")   #If we get to the time limit, without the window fully loading, 


    def openLibreOffice(self):
        """Reactivates the correct, open LibreOffice file"""

        if self.file is None or not self.file.isAlive:            #if there isn't any file reference stored, or the window was closed...
            raise Exception("File is unavailable.")               #...raise an error
        if not self.file.activate(wait=True):                     #Otherwise; activate the file window, and wait for it to activate. If that failed...
                raise Exception("Could not activate document.")   #...raise a different error. Couldn't wake it up!


    def openEllipsus(self):
        """Reactivates the right, open Ellipsus tab"""

        if self.browser is None or not self.browser.isAlive:      #if there isn't a link stored, or the tab got closed...
            raise Exception("The right tab is unavailable.")      #...tell the user we can't reach the tab
        if not self.browser.activate(wait=True):                  #Otherwise; tell the program to activate the tab, and wait for it to do so. If that fails...
            raise Exception("Could not activate Ellipsus.")       #...tell the user we couldn't wake it up!


