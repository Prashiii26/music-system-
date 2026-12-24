import pygame
import os
import time

pygame.init()
pygame.mixer.init()


#nodes

class SongNode:
    def __init__(self, song_path):
        self.song = song_path
        self.next = None
        self.prev = None



class Playlist:

    def __init__(self):
        self.head = None
        self.tail = None
        self.current = None

    def add_song(self, song_path):

        node = SongNode(song_path)

        if self.head is None:
            self.head = node
            self.tail = node

        else:
            self.tail.next = node
            node.prev = self.tail
            self.tail = node

    def load_folder(self, folder):

        for file in os.listdir(folder):
            if file.endswith(".mp3") or file.endswith(".wav"):
                self.add_song(os.path.join(folder, file))

        self.current = self.head

    def show_playlist(self):

        temp = self.head
        count = 1

        while temp:

            print(count, "-", os.path.basename(temp.song))
            temp = temp.next
            count += 1

    def play_current(self):

        if self.current is None:
            print("Playlist Empty")
            return

        pygame.mixer.music.load(self.current.song)
        pygame.mixer.music.play()

        print("\nNow Playing:",
              os.path.basename(self.current.song))

    def next_song(self):

        if self.current and self.current.next:

            self.current = self.current.next
            self.play_current()

        else:
            print("No Next Song")

    def previous_song(self):

        if self.current and self.current.prev:

            self.current = self.current.prev
            self.play_current()

        else:
            print("No Previous Song")

    def delete_current(self):

        if self.current is None:
            return

        print("Deleted:",
              os.path.basename(self.current.song))

        temp = self.current

        # Only one node
        if self.head == self.tail:

            self.head = None
            self.tail = None
            self.current = None
            pygame.mixer.music.stop()
            return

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

    def auto_next(self):

        if not pygame.mixer.music.get_busy():

            if self.current and self.current.next:

                self.current = self.current.next
                self.play_current()


#main

playlist = Playlist()

folder = "songs"

playlist.load_folder(folder="music")

if playlist.head is None:
    print("No songs found.")
    quit()

playlist.show_playlist()

playlist.play_current()

while True:

    playlist.auto_next()

    print("\n========== MENU ==========")
    print("1. Next Song")
    print("2. Previous Song")
    print("3. Delete Current Song")
    print("4. Show Playlist")
    print("5. Play Current")
    print("6. Exit")

    choice = input("Choice: ")

    if choice == "1":
        playlist.next_song()

    elif choice == "2":
        playlist.previous_song()

    elif choice == "3":
        playlist.delete_current()

    elif choice == "4":
        playlist.show_playlist()

    elif choice == "5":
        playlist.play_current()

    elif choice == "6":
        pygame.mixer.music.stop()
        break

    time.sleep(0.2)