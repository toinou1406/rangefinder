import tkinter as tk
from tkinter import simpledialog, messagebox
from PIL import ImageGrab, ImageTk
import math
import time

class RangefinderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("War Thunder Rangefinder")

        self.root.geometry("400x100") # Set a fixed size for the main window
        self.root.attributes("-topmost", True) # Keep the control window on top

        self.mode_label = tk.Label(root, text="Mode: None", font=("Arial", 12))
        self.mode_label.pack(pady=5)

        control_frame = tk.Frame(root)
        control_frame.pack(pady=10)

        self.setup_button = tk.Button(control_frame, text="Set Scale", command=self.setup_scale)
        self.setup_button.pack(side=tk.LEFT, padx=5)

        self.measure_button = tk.Button(control_frame, text="Measure Distance", command=self.measure_distance)
        self.measure_button.pack(side=tk.LEFT, padx=5)

        self.distance_label = tk.Label(root, text="Distance: N/A", font=("Arial", 12, "normal"))
        self.distance_label.pack(pady=5)

        self.scale = None
        self.drawing = False
        self.start_x = None
        self.start_y = None
        self.line = None
        self.current_mode = None
        self.screenshot_window = None

    def take_screenshot(self):
        self.root.iconify()
        screenshot = ImageGrab.grab()
        self.root.deiconify()
        return screenshot

    def setup_scale(self):
        self.current_mode = "setup"
        self.mode_label.config(text="Mode: Set Scale")
        self.capture_and_display_fullscreen()

    def measure_distance(self):
        if not self.scale:
            messagebox.showerror("Error", "Scale not set. Please set the scale first.")
            return
        self.current_mode = "measure"
        self.mode_label.config(text="Mode: Measure Distance")
        self.capture_and_display_fullscreen()

    def capture_and_display_fullscreen(self):
        self.root.iconify() # Hide main window before taking screenshot
        time.sleep(0.2) # Small delay to ensure window is hidden
        screenshot = ImageGrab.grab()
        self.root.deiconify() # Show main window again

        self.screenshot_window = tk.Toplevel(self.root)
        self.screenshot_window.attributes("-fullscreen", True)
        self.screenshot_window.attributes("-topmost", True)

        canvas = tk.Canvas(self.screenshot_window, cursor="cross")
        canvas.pack(fill=tk.BOTH, expand=True)

        tk_screenshot = ImageTk.PhotoImage(screenshot)
        canvas.create_image(0, 0, anchor=tk.NW, image=tk_screenshot)
        # Keep a reference to the image to prevent it from being garbage collected
        canvas.image = tk_screenshot

        canvas.bind("<ButtonPress-1>", lambda event: self.on_button_press(event, canvas))
        canvas.bind("<B1-Motion>", lambda event: self.on_mouse_drag(event, canvas))
        canvas.bind("<ButtonRelease-1>", lambda event: self.on_button_release(event, canvas))

    def on_button_press(self, event, canvas):
        self.drawing = True
        self.start_x = event.x
        self.start_y = event.y
        self.line = canvas.create_line(self.start_x, self.start_y, self.start_x, self.start_y, fill="red", width=3)

    def on_mouse_drag(self, event, canvas):
        if self.drawing:
            canvas.coords(self.line, self.start_x, self.start_y, event.x, event.y)

    def on_button_release(self, event, canvas):
        if not self.drawing:
            return

        self.drawing = False
        end_x, end_y = event.x, event.y
        pixel_length = math.sqrt((end_x - self.start_x)**2 + (end_y - self.start_y)**2)

        # Close the fullscreen window
        self.screenshot_window.destroy()
        self.screenshot_window = None

        if self.current_mode == "setup":
            known_distance = simpledialog.askfloat("Known Distance", "Enter the known distance in meters:", parent=self.root)
            if known_distance and known_distance > 0:
                self.scale = known_distance / pixel_length
                messagebox.showinfo("Success", f"Scale set: 1 pixel = {self.scale:.4f} meters")
        elif self.current_mode == "measure":
            if self.scale:
                distance = pixel_length * self.scale
                self.distance_label.config(text=f"Distance: {distance:.2f} meters", fg="red", font=("Arial", 12, "bold"))
            else:
                messagebox.showerror("Error", "Scale not set. Please set the scale first.")

if __name__ == "__main__":
    root = tk.Tk()
    app = RangefinderApp(root)
    root.mainloop()