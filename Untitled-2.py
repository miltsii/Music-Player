import tkinter as tk
from tkinter import filedialog, messagebox
import pygame
import os
from PIL import Image, ImageTk
from mutagen.mp3 import MP3
import sys

# Ääni
pygame.mixer.init()

playlist = []
current_index = -1
paused = False
radio_soi = False   # === RADIO LISÄTTY ===
PLAYLIST_FILE = "playlist.txt"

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

# ================= ROOT =================
root = tk.Tk()
root.title("♡ Musiikkisoitin ♡")
root.geometry("330x380")
root.resizable(False, False)
root.config(bg=light_theme["bg"])

# === RADIO LISÄTTY ===
radio_var = tk.StringVar(master=root)

radio_stations = {
    "Nova": "https://stream.novaradio.fi/novamp3",
    "Yle Klassinen": "https://yleradiolive.akamaized.net/hls/live/2027672/yleklassinen/master.m3u8",
    "Basso": "https://stream.basso.fi/basso",
    "HitMix 80s": "https://stream.hitmix.fi/hitmix80s",
    "Kasari": "https://stream.kasari.fi/kasari"
}

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# ================= TAUSTAKUVAT =================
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

# ================= FUNKTIOT =================
def add_song():
    files = filedialog.askopenfilenames(filetypes=[("MP3 Files", "*.mp3")])
    for f in files:
        playlist.append(f)
        playlist_box.insert(tk.END, name(f))
    save_playlist()

def remove_song():
    global current_index, paused
    try:
        index = playlist_box.curselection()[0]
    except:
        messagebox.showwarning("Ei valintaa", "Valitse biisi!")
        return

    if index == current_index:
        pygame.mixer.music.stop()
        paused = False

    playlist.pop(index)
    playlist_box.delete(index)
    save_playlist()
    current_index = -1
    update_now_playing()

def play_song():
    global current_index, paused, radio_soi

    if not playlist:
        return

    radio_soi = False
    radio_var.set("")   # radio pois kun MP3 alkaa

    try:
        current_index = playlist_box.curselection()[0]
    except:
        current_index = 0

    pygame.mixer.music.stop()
    pygame.mixer.music.load(playlist[current_index])
    pygame.mixer.music.play()

    paused = False
    play_btn.config(text="Pause")
    update_now_playing()

def pause_song():
    global paused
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
    play_song()

def prev_song():
    global current_index
    if not playlist:
        return
    current_index = (current_index - 1) % len(playlist)
    play_song()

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

def update_now_playing():
    if current_index >= 0 and current_index < len(playlist):
        now_playing.config(text=f"♡ Soi nyt: {os.path.basename(playlist[current_index])}")
    else:
        now_playing.config(text="♡ Ei mitään soitossa")

# === RADIO LISÄTTY ===
def play_radio():
    global radio_soi, paused, current_index

    station = radio_var.get()
    if not station:
        return

    pygame.mixer.music.stop()
    pygame.mixer.music.load(radio_stations[station])
    pygame.mixer.music.play()

    radio_soi = True
    paused = False
    current_index = -1
    play_btn.config(text="Pause")
    now_playing.config(text=f"📻 Soi nyt: {station}")

# ================= UI =================
title = tk.Label(root, text="♡ Musiikkisoitin ♡", bg="#e781c3", fg="#FFFFFF", font=("agave", 14))
title.pack(pady=5)

playlist_frame = tk.Frame(root, bg=light_theme["bg"])
playlist_frame.pack(pady=5)

playlist_box = tk.Listbox(playlist_frame, width=42, height=8,
                          bg=light_theme["list_bg"], fg=light_theme["fg"])
playlist_box.pack(side=tk.LEFT, fill=tk.BOTH)

scrollbar = tk.Scrollbar(playlist_frame)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
playlist_box.config(yscrollcommand=scrollbar.set)
scrollbar.config(command=playlist_box.yview)

load_playlist()

now_playing = tk.Label(root, text="🎶 Ei mitään soitossa",
                       bg=light_theme["bg"], fg=light_theme["fg"], font=("agave", 8))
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

theme_btn = tk.Button(action_frame, text="🌙 / ☀️", command=lambda: None, width=10)
theme_btn.grid(row=0, column=1, padx=5)

# === RADIO UI LISÄTTY ===
radio_frame = tk.Frame(root, bg=light_theme["bg"])
radio_frame.pack(pady=3)

tk.Label(radio_frame, text="📻 Radio",
         bg=light_theme["bg"], fg=light_theme["fg"],
         font=("agave", 8, "bold")).grid(row=0, column=0, columnspan=2, sticky="w")

r = 1
c = 0
for s in radio_stations:
    tk.Radiobutton(
        radio_frame,
        text=s,
        variable=radio_var,
        value=s,
        command=play_radio,
        bg=light_theme["bg"],
        fg=light_theme["fg"],
        font=("agave", 7),
        padx=2
    ).grid(row=r, column=c, sticky="w")
    c += 1
    if c > 1:
        c = 0
        r += 1

volume_frame = tk.Frame(root, bg=light_theme["bg"])
volume_frame.pack(pady=5)

volume_label = tk.Label(volume_frame, text="Äänenvoimakkuus", bg=light_theme["bg"])
volume_label.pack()

volume_slider = tk.Scale(volume_frame, from_=0, to=1, orient=tk.HORIZONTAL,
                         resolution=0.1, command=set_volume, length=250)
volume_slider.set(0.7)
volume_slider.pack()

root.mainloop()


