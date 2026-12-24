import pygame
import os
import tkinter as tk
from tkinter import filedialog, messagebox

pygame.init()
pygame.mixer.init()


# Node

class SongNode:

    def __init__(self, song_path):
        self.song = song_path
        self.next = None
        self.prev = None


# Playlist - Doubly Linked List

class Playlist:

    def __init__(self):
        self.head = None
        self.tail = None
        self.current = None

    # Add a song to the linked list
    def add_song(self, song_path):

        node = SongNode(song_path)

        if self.head is None:
            self.head = node
            self.tail = node

        else:
            self.tail.next = node
            node.prev = self.tail
            self.tail = node

    # Load songs from folder
    def load_folder(self, folder):

        self.head = None
        self.tail = None
        self.current = None

        for file in os.listdir(folder):

            if file.lower().endswith((".mp3", ".wav")):
                full_path = os.path.join(folder, file)
                self.add_song(full_path)

        self.current = self.head

    # Play current song
    def play_current(self):

        if self.current is None:
            return False

        pygame.mixer.music.load(self.current.song)
        pygame.mixer.music.play()

        return True

    # Next song
    def next_song(self):

        if self.current and self.current.next:

            self.current = self.current.next
            self.play_current()
            return True

        return False

    # Previous song
    def previous_song(self):

        if self.current and self.current.prev:

            self.current = self.current.prev
            self.play_current()
            return True

        return False

    # Delete current node
    def delete_current(self):

        if self.current is None:
            return False

        temp = self.current

        # Only one node
        if self.head == self.tail:

            self.head = None
            self.tail = None
            self.current = None

            pygame.mixer.music.stop()

            return True

        # Head
        if temp == self.head:

            self.head = self.head.next
            self.head.prev = None
            self.current = self.head

        # Tail
        elif temp == self.tail:

            self.tail = self.tail.prev
            self.tail.next = None
            self.current = self.tail

        # Middle
        else:

            temp.prev.next = temp.next
            temp.next.prev = temp.prev
            self.current = temp.next

        self.play_current()

        return True

    # Automatically play next song
    def auto_next(self):

        if self.current and not pygame.mixer.music.get_busy():

            if self.current.next:
                self.current = self.current.next
                self.play_current()
                return True

        return False


# GUI

class MusicPlayerGUI:

    def __init__(self, root):

        self.root = root

        self.root.title("Music Player")
        self.root.geometry("700x550")
        self.root.resizable(False, False)

        self.playlist = Playlist()
        self.paused = False

        # Title

        title = tk.Label(
            root,
            text="🎵 MUSIC PLAYER",
            font=("Arial", 24, "bold")
        )

        title.pack(pady=15)

        # Current song

        self.current_song_label = tk.Label(
            root,
            text="No song playing",
            font=("Arial", 14)
        )

        self.current_song_label.pack(pady=5)

        # Playlist

        playlist_frame = tk.Frame(root)
        playlist_frame.pack(pady=15)

        scrollbar = tk.Scrollbar(playlist_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.song_list = tk.Listbox(
            playlist_frame,
            width=65,
            height=15,
            font=("Arial", 11),
            yscrollcommand=scrollbar.set
        )

        self.song_list.pack(side=tk.LEFT)

        scrollbar.config(command=self.song_list.yview)

        # Folder button

        folder_frame = tk.Frame(root)
        folder_frame.pack(pady=5)

        select_button = tk.Button(
            folder_frame,
            text="📁 Select Folder",
            width=15,
            command=self.select_folder
        )

        select_button.pack(side=tk.LEFT, padx=5)

        # Music controls

        control_frame = tk.Frame(root)
        control_frame.pack(pady=15)

        previous_button = tk.Button(
            control_frame,
            text="⏮ Previous",
            width=12,
            command=self.previous_song
        )

        previous_button.pack(side=tk.LEFT, padx=5)

        self.play_button = tk.Button(
            control_frame,
            text="▶ Play",
            width=12,
            command=self.play_song
        )

        self.play_button.pack(side=tk.LEFT, padx=5)

        next_button = tk.Button(
            control_frame,
            text="Next ⏭",
            width=12,
            command=self.next_song
        )

        next_button.pack(side=tk.LEFT, padx=5)

        # Pause and delete

        control_frame2 = tk.Frame(root)
        control_frame2.pack(pady=5)

        self.pause_button = tk.Button(
            control_frame2,
            text="⏸ Pause",
            width=12,
            command=self.pause_resume
        )

        self.pause_button.pack(side=tk.LEFT, padx=5)

        delete_button = tk.Button(
            control_frame2,
            text="🗑 Delete",
            width=12,
            command=self.delete_song
        )

        delete_button.pack(side=tk.LEFT, padx=5)

        # Status

        self.status_label = tk.Label(
            root,
            text="Ready",
            font=("Arial", 10)
        )

        self.status_label.pack(pady=10)

        self.check_song_status()

        self.root.protocol("WM_DELETE_WINDOW", self.close)

    # Select folder

    def select_folder(self):

        folder = filedialog.askdirectory(
            title="Select Music Folder"
        )

        if not folder:
            return

        self.playlist.load_folder(folder)

        self.update_playlist_display()

        if self.playlist.head is None:

            messagebox.showwarning(
                "No Songs",
                "No MP3 or WAV files were found."
            )

            self.current_song_label.config(
                text="No songs found"
            )

            return

        self.playlist.play_current()
        self.update_current_song()

        self.status_label.config(
            text="Folder loaded successfully"
        )

    # Update playlist display

    def update_playlist_display(self):

        self.song_list.delete(0, tk.END)

        temp = self.playlist.head
        count = 1

        while temp:

            song_name = os.path.basename(temp.song)

            self.song_list.insert(
                tk.END,
                f"{count}. {song_name}"
            )

            temp = temp.next
            count += 1

        self.highlight_current()

    # Highlight current song

    def highlight_current(self):

        self.song_list.selection_clear(0, tk.END)

        temp = self.playlist.head
        index = 0

        while temp:

            if temp == self.playlist.current:

                self.song_list.selection_set(index)
                self.song_list.see(index)

                break

            temp = temp.next
            index += 1

    # Update current song

    def update_current_song(self):

        if self.playlist.current:

            name = os.path.basename(
                self.playlist.current.song
            )

            self.current_song_label.config(
                text=f"Now Playing: {name}"
            )

            self.status_label.config(
                text="Playing"
            )

            self.highlight_current()

        else:

            self.current_song_label.config(
                text="No song playing"
            )

    # Play

    def play_song(self):

        if self.playlist.current is None:

            messagebox.showinfo(
                "No Songs",
                "Please select a music folder first."
            )

            return

        self.playlist.play_current()

        self.paused = False

        self.pause_button.config(
            text="⏸ Pause"
        )

        self.update_current_song()

    # Pause / Resume

    def pause_resume(self):

        if self.playlist.current is None:
            return

        if not self.paused:

            pygame.mixer.music.pause()

            self.paused = True

            self.pause_button.config(
                text="▶ Resume"
            )

            self.status_label.config(
                text="Paused"
            )

        else:

            pygame.mixer.music.unpause()

            self.paused = False

            self.pause_button.config(
                text="⏸ Pause"
            )

            self.status_label.config(
                text="Playing"
            )

    # Next

    def next_song(self):

        if self.playlist.next_song():

            self.paused = False

            self.pause_button.config(
                text="⏸ Pause"
            )

            self.update_current_song()

        else:

            self.status_label.config(
                text="No next song"
            )

    # Previous

    def previous_song(self):

        if self.playlist.previous_song():

            self.paused = False

            self.pause_button.config(
                text="⏸ Pause"
            )

            self.update_current_song()

        else:

            self.status_label.config(
                text="No previous song"
            )

    # Delete

    def delete_song(self):

        if self.playlist.current is None:
            return

        song_name = os.path.basename(
            self.playlist.current.song
        )

        confirm = messagebox.askyesno(
            "Delete Song",
            f"Remove '{song_name}' from playlist?"
        )

        if not confirm:
            return

        self.playlist.delete_current()

        self.paused = False

        self.pause_button.config(
            text="⏸ Pause"
        )

        self.update_playlist_display()
        self.update_current_song()

    # Automatically play next song

    def check_song_status(self):

        if (
            self.playlist.current
            and not self.paused
            and not pygame.mixer.music.get_busy()
        ):

            if self.playlist.current.next:

                self.playlist.next_song()
                self.update_current_song()

        self.root.after(
            500,
            self.check_song_status
        )

    # Close program

    def close(self):

        pygame.mixer.music.stop()
        pygame.quit()
        self.root.destroy()


# Main

root = tk.Tk()

app = MusicPlayerGUI(root)

root.mainloop()