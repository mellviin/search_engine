import webview
import keyboard
import threading

print("Starting SpideR...")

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
print("Finished Starting SpideR")