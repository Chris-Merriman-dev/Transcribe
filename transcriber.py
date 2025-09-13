'''
Created By : Christian Merriman

Date : 5/7/25

Purpose : Simple application that will take a video or audio and transcribe it to text.
When you click the OK button to transcribe, the app will lock up while its processing. I left it like 
this because this was a quick app i made to help someone.

It will do three separate types of text files.
1. With time stamps.
2. Just a block of text.
3. Each sentence is on a new line.

'''
import whisper
import os
import tkinter as tk
from tkinter import messagebox
from tkinter import filedialog as fd
import tkinter.ttk as ttk
import re
import multiprocessing

#apps background color
BACKGROUND_COLOR = "FloralWhite"

#file types to use
filetypes = [
    ("Video files", ("*.mp4", "*.mkv", "*.mov", "*.avi", "*.webm", "*.flv", "*.mpeg", "*.mpg")),
    ("Audio files", ("*.mp3", "*.wav", "*.m4a", "*.flac", "*.aac", "*.ogg", "*.wma", "*.opus"))
]

# Define supported extensions
SUPPORTED_AUDIO = ('.mp3', '.wav', '.m4a', '.flac', '.aac', '.ogg', '.wma', '.opus')
SUPPORTED_VIDEO = ('.mp4', '.mkv', '.mov', '.avi', '.webm', '.flv', '.mpeg', '.mpg')

#window class for app
class BasicWindow:

    def __init__(self):
        self.init_GUI_TTK()

    def init_GUI_TTK(self) -> None:
        #lets us know if our inits valid, to start app
        self.valid_init = True

        #get screen resolution
        self.screen_resolution = self.get_monitor_resolution()        
        
        #set dimensions and positions
        #set to middle of screen
        root_width = 500
        root_height = 500
        width = self.screen_resolution[0]
        height = self.screen_resolution[1]

        x_pos, y_pos = self.get_Window_Center_Pos(self.screen_resolution[0], self.screen_resolution[1], root_width, root_height)

        #check screen size, to see if it fits into screen res
        if(width < root_width or height < root_height):
            #doesnt fit, so set init to False and return
            messagebox.showerror('Bad Screen Resoultion','Screen Resolution is too small. Need at least, 1920 x 1080.')
            self.valid_init = False
            return

        #create main window frame
        self.root_window = tk.Tk()

        #set our window geometry and settings
        self.root_window.geometry(str(root_width) + 'x' + str(root_height) + '+' + str(x_pos) + '+' + str(y_pos))
        self.root_window.title('Audio Transcriber')
        self.root_window.resizable(width=False, height=False)
        self.root_window.configure(bg=BACKGROUND_COLOR)

        #create our window style
        self.style = ttk.Style()

        #set our windows theme
        if 'winnative' in self.style.theme_names():
            self.theme = 'winnative'
        else:
            self.theme = 'default'

        self.style.theme_use(self.theme)

        #setup 5 columns
        for i in range(5):
            self.root_window.columnconfigure(index=i, minsize=root_width/4, weight=1)

        #setup 5 rows
        for i in range(5):
            self.root_window.rowconfigure(index=i, minsize=root_height/12, weight=1)

        #init our gui buttons
        self.init_GUI_TTK_Buttons(self.root_window, self.style)

        #init our apps root menu
        #self.init_GUI_Menu(self.root_window, self.style)

        #set window to top most window and the focus
        self.root_window.attributes('-topmost', True)
        self.root_window.update()
        self.root_window.attributes('-topmost', False)
        self.root_window.update()

        #method to call on windows close
        self.root_window.protocol("WM_DELETE_WINDOW", self.exit)
    def start(self) -> None:
        self.root_window.mainloop()

    def exit(self) -> None:
        self.root_window.destroy()

    def get_monitor_resolution(self) -> list:
        """
        Gets the screen resoultion for current monitor. (works with multiple monitors)

        geometry (str): The standard Tk geometry string.
            [width]x[height]+[left]+[top]

        Returns:
            (list)
            [width, heigh, left, top]
        """
        root = tk.Tk()
        root.update_idletasks()
        root.attributes('-fullscreen', True)
        root.state('iconic')
        geometry = root.winfo_geometry()
        root.destroy()

        #create a list of the attributes
        #get our index positions
        indexes = []
        indexes.append(geometry.find('x'))
        indexes.append(geometry.find('+'))
        indexes.append(geometry.find('+', indexes[1]+1))

        #now sort the data
        width = int(geometry[:indexes[0]])
        height = int(geometry[indexes[0]+1:indexes[1]])
        left = int(geometry[indexes[1]+1:indexes[2]])
        right = int(geometry[indexes[2]+1:])

        #return geometry
        return [width, height, left, right]



    '''
        get_Window_Center_Pos :
        Gets our screens center position
    '''
    def get_Window_Center_Pos(self, screenwidth, screenheight, windowwidth, windowheight) -> tuple:
        #set dimensions and positions
        #set to middle of screen
        x_pos = int((screenwidth - windowwidth) / 2)
        y_pos = int((screenheight - windowheight) / 2)

        return (x_pos, y_pos)
    
    def init_GUI_TTK_Buttons(self, root, style) -> None:
        
        #configure our buttons fonts
        style.configure("ButtonDesign1.Toolbutton", font="Helvetica 20 bold", anchor="center")

        #map the styles for buttons, for each action
        style.map("ButtonDesign1.Toolbutton",   
                    background=[('active', 'AntiqueWhite2'), 
                                ('pressed', 'white'),
                                ('disabled', 'AntiqueWhite'),
                                ('!disabled', "AntiqueWhite")],
                    foreground=[('active', 'RoyalBlue4'),
                                ('pressed', 'black'),
                                ('disabled', 'AntiqueWhite2'),
                                ('!disabled', 'RoyalBlue2')]) #NavajoWhite4


        #hide and show camera button
        self.load_file_button_main_root = ttk.Button(
                        root,
                        text="Load File",
                        command=self.load_file,
                        padding=(0,2),
                        width=20,
                        style="ButtonDesign1.Toolbutton"
                    )
        
        self.load_file_button_main_root.grid(row=1, column=1, columnspan=2, sticky=tk.NSEW)

        #exit app button
        self.exit_button_main_root = ttk.Button(
                        root,
                        text="Exit",
                        command=self.exit,
                        padding=(0,2),
                        width=20,
                        style="ButtonDesign1.Toolbutton"
                    )
        
        self.exit_button_main_root.grid(row=3, column=1, columnspan=2, sticky=tk.NSEW)

    #make sure we have a supported file type
    def is_supported_file(self, filepath):
        ext = os.path.splitext(filepath)[1].lower()
        return ext in SUPPORTED_AUDIO or ext in SUPPORTED_VIDEO

    def load_file(self):
        file = fd.askopenfile(
                title="Open an Audio or Video File",
                initialdir=os.getcwd(),
                filetypes= filetypes )
        
        if file:
            if self.is_supported_file(file.name):
                print("Load Success!")
                self.load_file_button_main_root['state'] = 'disabled'

                messagebox.showinfo("Transcribing", "It will now transcribe file. This may take awhile, please wait. Click to continue.")

                #load transcribe file after certain time
                self.root_window.after(100, lambda: self.transcribe_file(file.name))
            else:
                messagebox.showerror("Unsupported file", "The selected file type is not supported.")
    
    def format_timestamp(self, seconds):
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = seconds % 60
        return f"{hours:02}:{minutes:02}:{secs:05.2f}"

    #handles the transcribing the files and saving them.
    def transcribe_file(self, file):
        model = whisper.load_model("base")
        #model = whisper.load_model("small")
        result = model.transcribe(file)
        print(result["text"])

        text_transcription = result["text"]

        # Save the plain text transcription to a file
        with open("transcription1.txt", "w") as text_file:
            text_file.write(text_transcription)

        # Use regex to split the transcription into sentences based on common sentence-ending punctuation
        sentences = re.split(r'(?<=[.!?]) +', text_transcription)

        # Save the sentences to a file with each sentence on a new line
        with open("transcription2.txt", "w") as text_file:
            for sentence in sentences:
                # Write each sentence to a new line
                text_file.write(sentence.strip() + "\n")  # Strip any extra spaces at the start/end

        # Get the segments with timestamps
        segments = result["segments"]

        # Save the transcription with timestamps to another file
        with open("transcription_with_timestamps.txt", "w") as timestamp_file:
            for segment in segments:
                start_time = self.format_timestamp(segment["start"])
                end_time = self.format_timestamp(segment["end"])
                segment_text = segment["text"]
                timestamp_file.write(f"[{start_time} - {end_time}]: {segment_text}\n")

        saved_to = "Transcription saved to 'transcription1.txt', 'transcription2.txt' and 'transcription_with_timestamps.txt'."
        print("Transcription saved to 'transcription.txt' and 'transcription_with_timestamps.txt'.")

        messagebox.showinfo("Transcribing Completed!", saved_to + " Click to continue.")
        self.load_file_button_main_root['state'] = 'normal'


if __name__ == "__main__":
    multiprocessing.freeze_support()
    app = BasicWindow()
    app.start()