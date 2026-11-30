import base64
import vlc
import glob
from natsort import natsorted
import curses
#import RPi.GPIO as GPIO
#import pn532.pn532 as nfc
#from pn532 import *
from pathlib import Path
import time
from pathlib import Path
import threading
from queue import Queue

ROOT_DIR = Path(__file__).resolve().parent.parent
ALBUMS_DIR = ROOT_DIR / "albums"

ACTION_QUEUE = Queue()
APP = None

class Context:
    # def __init__(self, initial_state, player, nfc_reader):
    def __init__(self, initial_state, player):
        self.state = None
        
        self.player = player
        # self.nfc_reader = nfc_reader

        self.set_state(initial_state)

    # -------------------------
    # State Management
    # -------------------------

    def set_state(self, new_state):
        self.state = new_state
        self.state.enter(self)

    def get_state(self):
        return self.state

    # -------------------------
    # State Behaviour
    # -------------------------

    def handle_action(self, action):
        self.state.handle_action(self, action)

    def handle_key(self, key):
        self.state.handle_key(self, key)

    def handle_nfc(self, album_name):
        self.state.handle_nfc(self, album_name)

    def tick(self):
        self.state.tick(self)

    # -------------------------
    # Player Helpers
    # -------------------------

    def load_album(self, album_name):
        self.player.load_album(album_name)
    
    def unload_album(self):
        self.player.unload_album()

    def play(self):
        self.player.play()

    def pause(self):
        self.player.pause()

    def stop(self):
        self.player.stop()

    def next_track(self):
        self.player.next_track()

    def previous_track(self):
        self.player.previous_track()

    def has_song_ended(self):
        return self.player.has_song_ended()

    def get_track_times(self):
        return self.player.get_track_times()

    def format_track_time(self, seconds):
        return self.player.format_track_time(seconds)

    def get_playlist(self):
        return self.player.get_playlist()

    def get_formatted_playlist(self):
        return self.player.get_formatted_playlist()

    def get_current_track(self):
        return self.player.get_current_track()

    def get_current_track_name(self):
        return self.player.get_current_track_name()

    def get_album_name(self):
        return self.player.get_album_name()
    
    # -------------------------
    # NFC Helpers
    # -------------------------
    
    def poll(self):
        return self.nfc_reader.poll()

    # -------------------------
    # Getters
    # -------------------------

    def get_state_name(self):
        return self.state.get_state_name()
    
    def get_playlist(self):
        return self.player.get_playlist()
    
    def get_current_track(self):
        return self.player.get_current_track()


class State:
    def enter(self, context):
        """
        We call this when the state becomes active
        Use this when we want to start scanning, playing etc...
        """
        pass

    def handle_action(self, context, action):
        """
        Handle the current queued action
        """
        pass

    def handle_key(self, context, key):
        """
        Handle keyboard input
        """
        pass

    def handle_nfc(self, context, nfc_reader):
        """
        Handle NFC events
        """
        pass
    
    def tick(self, context):
        """
        Handle state specific actions during main loop
        """
        pass

    def get_state_name(self):
        """
        Debug function
        """
        pass


class Playing(State):
    def enter(self, context):
        context.play()

    def handle_action(self, context, action):
        if action == "scan":
            context.set_state(Scanning())
        elif action == "previous":
            context.previous_track()
            context.play()
        elif action == "toggle play":
            context.set_state(Paused())
        elif action == "next":
            has_next = context.get_current_track() < len(context.get_playlist()) - 1
            if has_next: 
                context.next_track()
                context.play()
            else:
                context.set_state(Stopped())
        elif action == "stop":
            context.set_state(Stopped())
        

    def handle_key(self, context, key):
        if key == "ENTER":
            context.set_state(Paused())
        elif key == "LEFT":
            context.previous_track()
            context.play()
        elif key == "RIGHT":
            has_next = context.get_current_track() < len(context.get_playlist()) - 1
            if has_next: 
                context.next_track()
                context.play()
            else:
                context.set_state(Stopped())
        elif key == "UP":
            context.set_state(Scanning())
        elif key == "DOWN":
            context.set_state(Stopped())
            
    def tick(self, context):
        # If song has ended play the next track unless there is no next track in which case enter Stopped State
        if context.has_song_ended():
            has_next = context.get_current_track() < len(context.get_playlist()) - 1

            if has_next: 
                context.next_track()
                context.play()
            else:
                context.set_state(Stopped())

    def get_state_name(self):
        return "Playing"


class Paused(State):
    def enter(self, context):
        context.pause()

    def handle_action(self, context, action):
        if action == "scan":
            context.set_state(Scanning())
        elif action == "previous":
            context.previous_track()
        elif action == "toggle play":
            context.set_state(Playing())
        elif action == "next":
            has_next = context.get_current_track() < len(context.get_playlist()) - 1
            if has_next: 
                context.next_track()

            else:
                context.set_state(Stopped())
        elif action == "stop":
            context.set_state(Stopped())

    def handle_key(self, context, key):
        if key == "ENTER":
            context.set_state(Playing())
        elif key == "LEFT":
            context.previous_track()
        elif key == "RIGHT":
            has_next = context.get_current_track() < len(context.get_playlist()) - 1
            if has_next: 
                context.next_track()
            else:
                context.set_state(Stopped())
        elif key == "UP":
            context.set_state(Scanning())
        elif key == "DOWN":
            context.set_state(Stopped())

    def get_state_name(self):
        return "Paused"


class Scanning(State):
    def enter(self, context):
        context.stop()
        context.unload_album()

    def handle_action(self, context, action):
        if action == "stop":
            context.setState(Stopped())

    def handle_key(self, context, key):
        if key == "DOWN":
            context.set_state(Stopped())
    
    def handle_nfc(self, context, album_name):
        context.load_album(album_name)
        context.set_state(Playing())
        
    def tick(self, context):
        # Scan for NFC tag - Once found load and play
        if context.get_state_name() == "Scanning":
            #album_name = context.poll()
            #time.sleep(5)
            album_name = "AeroplaneOverSea"
            
            if album_name is not None:
                context.handle_nfc(album_name)

    def get_state_name(self):
        return "Scanning"


class Stopped(State):
    def enter(self, context):
        context.stop()
        context.unload_album()

    def handle_action(self, context, action):
        if action == "scan":
            context.set_state(Scanning())

    def handle_key(self, context, key):
        if key == "UP":
            context.set_state(Scanning())

    def get_state_name(self):
        return "Stopped"


class Player:
    def __init__(self):
        self.playlist = []
        self.album_name = None
        self.current_track = 0
        self.player = None

    def load_album(self, album_name):
        # Get all songs in album - Order them into queue
        album_path = ALBUMS_DIR / album_name
        album_name_file = album_path / "album.txt"

        self.album_name = album_name_file.read_text(encoding="utf-8").strip()
        mp3_files = list(album_path.glob("*.mp3"))

        self.playlist = natsorted(mp3_files)
        self.current_track = 0
        self.player = vlc.MediaPlayer(
            self.playlist[self.current_track]
        )
        
    def unload_album(self):
        if self.playlist != []:
            self.playlist = []

    def play(self):
        if self.player:
            self.player.play()

    def pause(self):
        if self.player:
            self.player.pause()

    def stop(self):
        if self.player:
            self.player.stop()

    def next_track(self):
        self.stop()

        self.current_track += 1

        self.player = vlc.MediaPlayer(
            self.playlist[self.current_track]
        )

    def previous_track(self):
        # If over 5 seconds has elapsed restart the song otherwise go to previous track
        if self.player and self.player.get_time() > 5000:
            self.player.set_time(0)
            return

        # To Previous Track if we are on first track then restart first track
        self.stop()

        self.current_track -= 1

        if self.current_track < 0:
            self.current_track = 0
            
        self.player = vlc.MediaPlayer(
            self.playlist[self.current_track]
        )

    def has_song_ended(self):
        return ( self.player and self.player.get_state() == vlc.State.Ended )

    def get_track_times(self):
        if self.player is None:
            return (None, None)

        elapsed_ms = self.player.get_time()
        duration_ms = self.player.get_length()

        elapsed_seconds = elapsed_ms // 1000
        duration_seconds = duration_ms // 1000

        if elapsed_seconds < 0 or duration_seconds <= 0:
            return (None, None)

        remaining_seconds = duration_seconds - elapsed_seconds

        return (elapsed_seconds, remaining_seconds)

    def format_track_time(self, seconds):
        if seconds is None:
            return None

        minutes, seconds = divmod(seconds, 60)
        
        return f"{minutes}:{seconds:02d}"

    def get_playlist(self):
        return self.playlist

    def get_formatted_playlist(self):
        formatted_playlist = []
        for song in self.playlist:
            song_path = Path(song)
            formatted_song = song_path.stem.split("-", 1)[1].strip()

            formatted_playlist.append(formatted_song)

        return formatted_playlist

    def get_album_name(self):
        return self.album_name

    def get_current_track(self):
        return self.current_track

    def get_current_track_name(self):
        track_index = self.get_current_track()
        playlist = self.get_formatted_playlist()

        if 0 <= track_index < len(playlist):
            return playlist[track_index]

        return None


# class NFCReader:
#     def __init__(self):
#         # UART connection
#         self.pn532 = PN532_UART(debug=False, reset=20)

#         # Configure PN532 to communicate with MiFare cards
#         self.pn532.SAM_configuration()
    
#     def poll(self):
#         # Check if a card is available to read
#         uid = self.pn532.read_passive_target(timeout=0.5)
        
#         if uid is None:
#             return None
        
#         # If so we attempt to read it
#         try:
#             # Set key
#             key_a = b'\xFF\xFF\xFF\xFF\xFF\xFF'
#             data_blocks = []

#             for x in range (2):
#                 # We need blocks one and two so increment index
#                 index = x + 1
        
#                 # Authenticate and read block
#                 self.pn532.mifare_classic_authenticate_block(uid, block_number=index, key_number=nfc.MIFARE_CMD_AUTH_A, key=key_a)
#                 block = self.pn532.mifare_classic_read_block(index)
        
#                 # Filter block and append to list
#                 block =  block.replace(b'\x00', b'').decode('utf-8')
#                 data_blocks.append(block)

#             # Append blocks 1 and 2 
#             album_name = data_blocks[0] + data_blocks[1] # Assume we always read two blocks
#             return album_name
#         except:
#             return None


def format_playlist(current_track, playlist):
    # Build output string from extracted file names in playlist - Highlight current track
    playlist_output = ""
    for index, song in enumerate(playlist):
        song_path = Path(song)
        formatted_song = song_path.stem

        if (index == current_track):
            formatted_song = "> " + formatted_song + " <"

        playlist_output += formatted_song + "\n"

    return playlist_output


def build_output(app, confirmation_action):
    # Return confirmation message if confirmation action is active
    if confirmation_action is not None:
        confirmation_action_output = ""
        if confirmation_action == "QUIT":
            confirmation_action_output = "quit"
        elif confirmation_action == "SHUTDOWN":
            confirmation_action_output = "shut down"
            
        return "Are you sure you want to " + confirmation_action_output + " [Y / N]"
    
    # Get app state - Add it to output
    state = app.get_state_name()
    output = state + "\n"

    # Stopped and Scanning states do not have playlists so output instructions
    if state == "Stopped":
        return output + "No album loaded. Press the up arrow to scan for an album"
    elif state == "Scanning":
        return output + "Please tap a card to load an album"
    
    # Get playlist - highlight current track - amend to output
    current_track = app.get_current_track()
    playlist = app.get_playlist()
    playlist_output = format_playlist(current_track, playlist) if playlist != [] else "No playlist found!"

    return output + playlist_output


def print_output(screen, output):
    # Clear screen, set output variables and transform output string into array
    screen.clear()
    max_y, max_x = screen.getmaxyx()
    lines = (output).split("\n")
    
    # Abort output if if output exceeds terminal size to prevent crashing.
    for i, line in enumerate(lines):
        if i >= max_y -1:
            break
        screen.addstr(i, 0, line[:max_x -1])

    screen.refresh()


def handle_output(app, screen, confirmation_action, previous_output):
    # Build output based on app state and whether a confirmation action has been chosen
    output = build_output(app, confirmation_action)

    # Do not unecessarily re-render - only render if output has been changed since last render
    if output != previous_output:
        print_output(screen, output)

    return output


def handle_action_input(app, key):
    confirmation_action = None

    if key == 10:
        app.handle_key("ENTER")
    elif key == curses.KEY_LEFT:
        app.handle_key("LEFT")
    elif key == curses.KEY_RIGHT:
        app.handle_key("RIGHT")
    elif key == curses.KEY_UP:
        app.handle_key("UP")
    elif key == curses.KEY_DOWN:
        app.handle_key("DOWN")
    elif key == ord("q") or key == ord("Q"):
        confirmation_action = "QUIT"
    elif key == curses.KEY_DC:
        confirmation_action = "SHUTDOWN"
    
    return confirmation_action


def handle_confirmation_input(key, confirmation_action):
    # If is "yes" continue with now confirmed action
    if key == ord("y") or key == ord("Y"):
        if confirmation_action == "QUIT":
            confirmation_action = "QUIT_CONFIRMED"
        elif confirmation_action == "SHUTDOWN":
            confirmation_action = "SHUTDOWN_CONFIRMED"

    # Otherwise reset confirmation_action to none
    elif key == ord("n") or key == ord("N"):
        confirmation_action = None
    else:
        pass    # Print bad input

    return confirmation_action


def system_shutdown():
    import subprocess
    subprocess.run(["sudo", "shutdown", "-h", "now"])


def main():
    global APP

    # Intialise classes
    player = Player()
    # nfc_reader = NFCReader()

    # Initialise application in Stopped state
    APP = Context(Stopped(), player)

    # Main loop
    while True:
        # Process queued frontend actions
        while not ACTION_QUEUE.empty():
            action = ACTION_QUEUE.get()
            APP.handle_action(action)
        
        APP.tick()

        #time.sleep(0.1)

def get_status():
    global APP

    elapsed, remaining = APP.get_track_times()

    return {
        "state": APP.get_state().__class__.__name__.lower(),
        "song_title": APP.get_current_track_name() or "Can't Find Track...",
        "album_name": APP.get_album_name() or "Can't find album name",
        "time_elapsed": APP.format_track_time(elapsed) or "0:00",
        "time_remaining": APP.format_track_time(remaining) or "0:00"
    }
