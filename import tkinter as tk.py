
import tkinter as tk
from tkinter import filedialog, messagebox
import pygame
import os
from PIL import Image, ImageTk
from mutagen.mp3 import MP3
from mutagen.id3 import ID3, APIC
import io
import sys
import threading
import requests
import vlc


#Ääni
pygame.mixer.init()

playlist = []
current_index = -1
paused = False
PLAYLIST_FILE = "playlist.txt"

mode = "music"

radio_stations = {
    "🎼 Klassinen": "https://icecast.live.yle.fi/radio/YleRadio1/icecast.audio",
    "💾 80-luku": "https://streams.80s80s.de/80s80s-mp3-128.mp3",
    "💿 90-luku": "https://streams.90s90s.de/90s90s-mp3-128.mp3",
    "📻 YleX": "https://icecast.live.yle.fi/radio/YleX/icecast.audio"
}

vlc_player = None



light_theme = {
    "bg": "#ffe6f2",
    "fg": "#000000",
    "list_bg": "#ffffff",
    "btn_bg": "#f2f2f2"
}

dark_theme = {
    "bg": "#2b2b2b",
    "fg": "#ffffff",
    "list_bg": "#3c3f41",
    "btn_bg": "#444444"
}

current_theme = "light"

root = tk.Tk()
root.title("♡ Musiikkisoitin ♡")
root.geometry("330x380")
root.resizable(False, False)
root.config(bg=light_theme["bg"])

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

#Taustakuvat
light_bg_image = None
dark_bg_image = None




try:
    img = Image.open(resource_path("kukat.png")).resize((330, 380))
    light_bg_image = ImageTk.PhotoImage(img, master=root)
except:
    pass

try:
    img = Image.open(resource_path("kukat2.jpg")).resize((330, 380))
    dark_bg_image = ImageTk.PhotoImage(img, master=root)
except:
    pass

bg_label = tk.Label(root)
bg_label.place(x=0, y=-10, relwidth=1, relheight=1)

if light_bg_image:
    bg_label.config(image=light_bg_image)

# Funktiot

def add_song():
    files = filedialog.askopenfilenames(filetypes=[("MP3 Files", "*.mp3")])
    for f in files:
        playlist.append(f)
        playlist_box.insert(tk.END, name(f))
    save_playlist()

def remove_song():
    global current_index, paused
    if not playlist:
        return
    try:
        index = playlist_box.curselection()[0]
    except:
        messagebox.showwarning("Ei valintaa", "Valitse biisi, jonka haluat poistaa!")
        return
    if index == current_index:
        pygame.mixer.music.stop()
        paused = False
    playlist.pop(index)
    playlist_box.delete(index)
    save_playlist()
    current_index = min(index, len(playlist) - 1) if playlist else -1
    update_now_playing()


def play_song():
    global current_index, paused
    if not playlist:
        return
    if paused:
        pygame.mixer.music.unpause()
        paused = False
        play_btn.config(text="Pause")
    else:
        try:
            current_index = playlist_box.curselection()[0]
        except:
            current_index = 0
        pygame.mixer.music.load(playlist[current_index])
        pygame.mixer.music.play()
        play_btn.config(text="Pause")
        update_now_playing()

def play_radio(station_name):
    global vlc_player, paused, mode
    mode = "radio"
    paused = False

    pygame.mixer.music.stop()

    if vlc_player:
        vlc_player.stop()

    vlc_player = vlc.MediaPlayer(radio_stations[station_name])
    vlc_player.play()

    play_btn.config(text="Pause")
    now_playing.config(text=f"📻 Radio: {station_name}")




def pause_song():
    global paused
    if not playlist:
        return
    if paused:
        pygame.mixer.music.unpause()
        play_btn.config(text="Pause")
        paused = False
    else:
        pygame.mixer.music.pause()
        play_btn.config(text="Play")
        paused = True

def next_song():
    global current_index
    if not playlist:
        return
    current_index = (current_index + 1) % len(playlist)
    pygame.mixer.music.load(playlist[current_index])
    pygame.mixer.music.play()
    play_btn.config(text="Pause")
    update_now_playing()


def prev_song():
    global current_index
    if not playlist:
        return
    current_index = (current_index - 1) % len(playlist)
    pygame.mixer.music.load(playlist[current_index])
    pygame.mixer.music.play()
    play_btn.config(text="Pause")
    update_now_playing()



def set_volume(val):
    pygame.mixer.music.set_volume(float(val))

def save_playlist():
    with open(PLAYLIST_FILE, "w", encoding="utf-8") as f:
        for song in playlist:
            f.write(song + "\n")

def load_playlist():
    if not os.path.exists(PLAYLIST_FILE):
        return
    with open(PLAYLIST_FILE, "r", encoding="utf-8") as f:
        for line in f:
            song = line.strip()
            if os.path.exists(song):
                playlist.append(song)
                playlist_box.insert(tk.END, name(song))

def name(filepath):
    audio = MP3(filepath)
    length = int(audio.info.length)
    return f"🎵 {os.path.basename(filepath)} [{length//60}:{length%60:02d}]"

def toggle_theme():
    global current_theme
    if current_theme == "light":
        current_theme = "dark"
        theme = dark_theme
        if dark_bg_image:
            bg_label.config(image=dark_bg_image)
    else:
        current_theme = "light"
        theme = light_theme
        if light_bg_image:
            bg_label.config(image=light_bg_image)

    root.config(bg=theme["bg"])
    title.config(bg=theme["bg"], fg=theme["fg"])
    playlist_box.config(bg=theme["list_bg"], fg=theme["fg"])
    btn_frame.config(bg=theme["btn_bg"])
    action_frame.config(bg=theme["btn_bg"])
    volume_frame.config(bg=theme["bg"])
    volume_label.config(bg=theme["bg"], fg=theme["fg"])

    for child in btn_frame.winfo_children():
        child.config(bg=theme["btn_bg"], fg=theme["fg"])

    remove_btn.config(bg=theme["btn_bg"], fg=theme["fg"])
    theme_btn.config(bg=theme["btn_bg"], fg=theme["fg"])
    now_playing.config(bg=theme["bg"], fg=theme["fg"])

    playlist_frame.config(bg=theme["bg"])
    scrollbar.config(bg=theme["btn_bg"])

    radio_frame.config(bg=theme["bg"])
    radio_menu.config(bg=theme["btn_bg"], fg=theme["fg"])




def update_now_playing():
    if current_index >= 0 and current_index < len(playlist):
        filename = os.path.basename(playlist[current_index])
        now_playing.config(text=f"♡ Soi nyt: {filename}")
    else:
        now_playing.config(text="♡ Ei mitään soitossa")

def play_stream(url):
    def stream():
        r = requests.get(url, stream=True)
        pygame.mixer.music.load(io.BytesIO(r.raw.read()))
        pygame.mixer.music.play()

    threading.Thread(target=stream, daemon=True).start()




#Grafiikka

title = tk.Label(root, text="♡ Musiikkisoitin ♡", bg="#e781c3", fg="#FFFFFF", font=("agave", 14))
title.pack(pady=5)

playlist_frame = tk.Frame(root, bg=light_theme["bg"])
playlist_frame.pack(pady=5)

playlist_box = tk.Listbox(
    playlist_frame,
    width=42,
    height=8,
    bg=light_theme["list_bg"],
    fg=light_theme["fg"]
)
playlist_box.pack(side=tk.LEFT, fill=tk.BOTH)

scrollbar = tk.Scrollbar(playlist_frame, orient=tk.VERTICAL)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

playlist_box.config(yscrollcommand=scrollbar.set)
scrollbar.config(command=playlist_box.yview)


load_playlist()

now_playing = tk.Label(
    root,
    text="🎶 Ei mitään soitossa",
    bg=light_theme["bg"],
    fg=light_theme["fg"],
    font=("agave", 8)
)
now_playing.pack(pady=1)


btn_frame = tk.Frame(root, bg=light_theme["btn_bg"])
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="Lisää", command=add_song, width=8).grid(row=0, column=0, padx=3)
tk.Button(btn_frame, text="Edellinen", command=prev_song, width=8).grid(row=0, column=1, padx=3)
play_btn = tk.Button(btn_frame, text="Soita", command=pause_song, width=8)
play_btn.grid(row=0, column=2, padx=3)
tk.Button(btn_frame, text="Seuraava", command=next_song, width=8).grid(row=0, column=3, padx=3)

action_frame = tk.Frame(root, bg=light_theme["btn_bg"])
action_frame.pack(pady=5)

remove_btn = tk.Button(action_frame, text="Poista", command=remove_song, width=15)
remove_btn.grid(row=0, column=0, padx=5)

theme_btn = tk.Button(action_frame, text="🌙 / ☀️", command=toggle_theme, width=10)
theme_btn.grid(row=0, column=1, padx=5)

volume_frame = tk.Frame(root, bg=light_theme["bg"])
volume_frame.pack(pady=5)

volume_label = tk.Label(volume_frame, text="Äänenvoimakkuus", bg=light_theme["bg"])
volume_label.pack()

volume_slider = tk.Scale(volume_frame, from_=0, to=1, orient=tk.HORIZONTAL,
                         resolution=0.1, command=set_volume, length=250)
volume_slider.set(0.7)
volume_slider.pack()

radio_frame = tk.Frame(root, bg=light_theme["bg"])
radio_frame.pack(pady=2)

radio_var = tk.StringVar(value="Valitse radio")

radio_menu = tk.OptionMenu(
    radio_frame,
    radio_var,
    *radio_stations.keys(),
    command=play_radio
)
radio_menu.config(width=8, font=("agave", 8))
radio_menu.pack()





#GIF
gif_win = tk.Toplevel(root)
gif_win.overrideredirect(True)
gif_win.attributes("-topmost", True)
gif_win.config(bg="magenta")
gif_win.attributes("-transparentcolor", "magenta")
gif_win.resizable(False, False)

gif_label = tk.Label(gif_win, bg="magenta", bd=0)
gif_label.pack()

gif_frames = []
gif_index = 0
gif_path = resource_path("gif5.gif")

try:
    gif = Image.open(gif_path)
    try:
        while True:
            frame = gif.copy().resize((72, 72))
            gif_frames.append(ImageTk.PhotoImage(frame))
            gif.seek(len(gif_frames))
    except EOFError:
        pass
except:
    gif_frames = []

def animate_gif():
    global gif_index
    if gif_frames:
        gif_label.config(image=gif_frames[gif_index])
        gif_index = (gif_index + 1) % len(gif_frames)
    root.after(80, animate_gif)

def hide_gif(event=None):
    gif_win.withdraw()

def show_gif(event=None):
    gif_win.deiconify()

def on_close():
    gif_win.destroy()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_close)



def update_gif_position():
    x = root.winfo_x()
    y = root.winfo_y()
    gif_win.geometry(f"+{x+180}+{y-49}")
    root.after(30, update_gif_position)

animate_gif()
update_gif_position()


root.bind("<Unmap>", hide_gif)   #ikkuna  piilotetaan
root.bind("<Map>", show_gif)     #ikkuna palautetaan


root.mainloop()


