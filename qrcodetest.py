# pip install qrcode pillow SpeechRecognition pyaudio
import qrcode
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, colorchooser
import speech_recognition as sr  

fg_color = "black"
bg_color = "white"
qr_history = []
logo_path = None

# Function to create QR code with selected colors and logo
def createQR(*args):
    data = text_entry.get()
    if data:
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)

        # Create image with selected foreground and background colors
        img = qr.make_image(fill_color=fg_color, back_color=bg_color).convert('RGB')

        # Add logo to the QR code if logo_path is set
        if logo_path:
            logo = Image.open(logo_path)
            logo = logo.resize((50, 50), Image.LANCZOS)
            img.paste(logo, ((img.size[0] - logo.size[0]) // 2, (img.size[1] - logo.size[1]) // 2), mask=logo if logo.mode == 'RGBA' else None)

        res_img = img.resize((250, 250))  # Resize QR Code
        tkimage = ImageTk.PhotoImage(res_img)
        qr_canvas.create_image(0, 0, anchor=tk.NW, image=tkimage)
        qr_canvas.image = tkimage

        # Store the generated QR code data in history
        qr_history.append(data)

    else:
        messagebox.showwarning("Warning", 'Enter Data in Entry First')

# Function to save QR code
def saveQR():
    data = text_entry.get()
    if data:
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)
        res_img = qr.make_image(fill_color=fg_color, back_color=bg_color).resize((250, 250))

        # Add logo if set
        if logo_path:
            logo = Image.open(logo_path)
            logo = logo.resize((50, 50), Image.LANCZOS)
            res_img.paste(logo, ((res_img.size[0] - logo.size[0]) // 2, (res_img.size[1] - logo.size[1]) // 2), mask=logo if logo.mode == 'RGBA' else None)

        path = filedialog.asksaveasfilename(defaultextension=".png")
        if path:
            res_img.save(path)
            messagebox.showinfo("Success", "QR Code is Saved")
    else:
        messagebox.showwarning("Warning", 'Enter Data in Entry First')

# Function to choose foreground color
def choose_fg_color():
    global fg_color
    color = colorchooser.askcolor(title="Select Foreground Color")
    if color[1]:  # Check if a color was selected
        fg_color = color[1]
        fg_color_btn.config(bg=fg_color)  # Update button background color for preview

# Function to choose background color
def choose_bg_color():
    global bg_color
    color = colorchooser.askcolor(title="Select Background Color")
    if color[1]:  # Check if a color was selected
        bg_color = color[1]
        bg_color_btn.config(bg=bg_color)  # Update button background color for preview

# Function to add logo to QR code
def add_logo():
    global logo_path
    logo_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp")])
    if logo_path:
        messagebox.showinfo("Logo", "Logo added successfully!")

# Function to handle mic input
def mic_input():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        try:
            messagebox.showinfo("Mic", "Listening...")
            audio = recognizer.listen(source)
            text = recognizer.recognize_google(audio)  # Recognize speech using Google API
            text_entry.delete(0, tk.END)  # Clear previous text
            text_entry.insert(0, text)  # Insert recognized text into the entry box
            messagebox.showinfo("Mic", f"Recognized Text: {text}")
        except sr.UnknownValueError:
            messagebox.showerror("Mic", "Sorry, I could not understand the audio.")
        except sr.RequestError:
            messagebox.showerror("Mic", "Could not request results from Google Speech Recognition service.")

# Function to display QR code history
def view_history():
    history_window = tk.Toplevel(root)
    history_window.title("QR Code History")
    history_window.geometry("300x400")
    history_window.resizable(0, 0)

    # Create a Listbox to display history
    listbox = tk.Listbox(history_window, width=40, height=15, font=("Sitka Small", 10))
    listbox.pack(padx=10, pady=10)

    # Insert QR code history into the Listbox
    for i, data in enumerate(qr_history):
        listbox.insert(tk.END, f"{i + 1}. {data}")

    # Function to load selected history item
    def load_from_history():
        selected_index = listbox.curselection()
        if selected_index:
            selected_data = qr_history[selected_index[0]]
            text_entry.delete(0, tk.END)
            text_entry.insert(0, selected_data)
            history_window.destroy()

    load_button = tk.Button(history_window, text="Load", command=load_from_history)
    load_button.pack(pady=5)

# Function to clear QR code
def clearQR():
    qr_canvas.delete("all")  # Remove the QR code from the canvas
    text_entry.delete(0, tk.END)  # Clear the text entry

# Set up the main window
root = tk.Tk()
root.title("QR Code Generator")
root.geometry("360x520")
root.resizable(0, 0)

# Frame for QR code display
frame1 = tk.Frame(root, bd=2, relief=tk.RAISED, bg='#455A64', highlightthickness=2, highlightbackground="#37474F")
frame1.place(x=45, y=20, width=280, height=250)

# Frame for entry and buttons
frame2 = tk.Frame(root, bd=2, relief=tk.SUNKEN, bg='#CFD8DC', highlightthickness=1, highlightbackground="#B0BEC5")
frame2.place(x=30, y=300, width=310, height=190)

# Canvas for displaying QR code
qr_canvas = tk.Canvas(frame1, bg="white", bd=0, highlightthickness=0)
qr_canvas.place(x=10, y=10, width=250, height=230)

# Entry for user to input data
text_entry = ttk.Entry(frame2, width=28, font=("Sitka Small", 11), justify=tk.CENTER)
text_entry.bind("<Return>", createQR)
text_entry.place(x=10, y=10)

# Sub-frame for buttons
button_frame = tk.Frame(frame2, bg='#CFD8DC')
button_frame.place(x=0, y=60, width=300, height=150)

# Button styling
button_style = {
    "font": ("Sitka Small", 9, "bold"),
    "foreground": "black",
    "activeforeground": "white",
    "width": 10,
}

# Buttons
btn_1 = tk.Button(button_frame, text="Create 🖼", bg="#0000FF", **button_style, command=createQR)
btn_1.grid(row=0, column=0, padx=5, pady=5)

btn_2 = tk.Button(button_frame, text="Save 💾", bg="#228B22", **button_style, command=saveQR)
btn_2.grid(row=0, column=1, padx=5, pady=5)

mic_btn = tk.Button(button_frame, text="Mic 🎤", bg="#FF0000", **button_style, command=mic_input)
mic_btn.grid(row=0, column=2, padx=5, pady=5)

fg_color_btn = tk.Button(button_frame, text="FG Color 🎨", bg="#800080", **button_style, command=choose_fg_color)
fg_color_btn.grid(row=1, column=0, padx=5, pady=5)

bg_color_btn = tk.Button(button_frame, text="BG Color 🖌", bg="#D5006D", **button_style, command=choose_bg_color)
bg_color_btn.grid(row=1, column=1, padx=5, pady=5)

logo_btn = tk.Button(button_frame, text="Add Logo 🖼", bg="#FF6F00", **button_style, command=add_logo)
logo_btn.grid(row=1, column=2, padx=5, pady=5)

history_btn = tk.Button(button_frame, text="History 📜", bg="#DA70D6", **button_style, command=view_history)
history_btn.grid(row=2, column=0, padx=5, pady=5)

exit_btn = tk.Button(button_frame, text="Exit ", bg="#CD5C5C", **button_style, command=root.quit)
exit_btn.grid(row=2, column=1, padx=5, pady=5)

clear_btn = tk.Button(button_frame, text="Clear ❌", bg="#F5F5DC", **button_style, command=clearQR)
clear_btn.grid(row=2, column=2, padx=5, pady=5)

root.mainloop()