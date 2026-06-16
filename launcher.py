import keyboard
import webbrowser

def open_spider():
    print("OPENING SPIDER")
    webbrowser.open_new("http://127.0.0.1:5000")

keyboard.add_hotkey(
    'alt+space',
    open_spider
)

print("SpideR Launcher Running...")
keyboard.wait()