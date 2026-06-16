import webview
import keyboard
import threading

window = None

def create_window():
    global window
    if window is None:
        window = webview.create_window(
            "SpideR",
            "http://127.0.0.1:5000",
            width=700,
            height=450,
            frameless=True,
            easy_drag=True,
            resizable=False
        )
        webview.start()

def open_spider():
    global window
    if window is None:
        threading.Thread(
            target=create_window,
            daemon=True
        ).start()

def close_spider():
    global window
    if window:
        print("Closing Spider")
        window.destroy()
        window = None

# keyboard.add_hotkey(
 #   'alt+shift+r',
  #  open_spider
#)

keyboard.add_hotkey(
    'esc',
    close_spider
)

print("SpideR Hotkeys Active")
print("Press Alt+Shift+R to open SpideR, Esc to close it.")

keyboard.wait()