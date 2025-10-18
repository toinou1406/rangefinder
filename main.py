import tkinter as tk
from tkinter import simpledialog, messagebox
from PIL import ImageGrab, ImageTk
import math

class RangefinderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("War Thunder Rangefinder")

        self.mode_label = tk.Label(root, text="Mode: None", font=("Arial", 12))
        self.mode_label.pack(pady=5)

        self.canvas = tk.Canvas(root, cursor="cross")
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.setup_button = tk.Button(root, text="Set Scale", command=self.setup_scale)
        self.setup_button.pack(side=tk.LEFT, padx=5, pady=5)

        self.measure_button = tk.Button(root, text="Measure Distance", command=self.measure_distance)
        self.measure_button.pack(side=tk.LEFT, padx=5, pady=5)

        self.distance_label = tk.Label(root, text="Distance: N/A")
        self.distance_label.pack(side=tk.RIGHT, padx=5, pady=5)

        self.scale = None
        self.drawing = False
        self.start_x = None
        self.start_y = None
        self.line = None
        self.current_mode = None

        self.canvas.bind("<ButtonPress-1>", self.on_button_press)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_button_release)

    def take_screenshot(self):
        self.root.iconify()
        screenshot = ImageGrab.grab()
        self.root.deiconify()
        return screenshot

    def setup_scale(self):
        messagebox.showinfo("Set Scale", "The screen will be captured. Draw a line on the minimap for a known distance.")
        self.current_mode = "setup"
        self.mode_label.config(text="Mode: Set Scale")
        self.capture_and_display_screenshot()

    def measure_distance(self):
        if not self.scale:
            messagebox.showerror("Error", "Scale not set. Please set the scale first.")
            return
        messagebox.showinfo("Measure Distance", "The screen will be captured. Draw a line on the minimap to measure its distance.")
        self.current_mode = "measure"
        self.mode_label.config(text="Mode: Measure Distance")
        self.capture_and_display_screenshot()

    def capture_and_display_screenshot(self):
        screenshot = self.take_screenshot()
        self.screenshot = screenshot
        self.tk_screenshot = ImageTk.PhotoImage(screenshot)
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.tk_screenshot)

    def on_button_press(self, event):
        self.drawing = True
        self.start_x = event.x
        self.start_y = event.y
        self.line = self.canvas.create_line(self.start_x, self.start_y, self.start_x, self.start_y, fill="red", width=2)

    def on_mouse_drag(self, event):
        if self.drawing:
            self.canvas.coords(self.line, self.start_x, self.start_y, event.x, event.y)

    def on_button_release(self, event):
        if not self.drawing:
            return

        self.drawing = False
        end_x, end_y = event.x, event.y
        pixel_length = math.sqrt((end_x - self.start_x)**2 + (end_y - self.start_y)**2)

        if self.current_mode == "setup":
            known_distance = simpledialog.askfloat("Known Distance", "Enter the known distance in meters:")
            if known_distance and known_distance > 0:
                self.scale = known_distance / pixel_length
                messagebox.showinfo("Success", f"Scale set: 1 pixel = {self.scale:.2f} meters")
        elif self.current_mode == "measure":
            if self.scale:
                distance = pixel_length * self.scale
                self.distance_label.config(text=f"Distance: {distance:.2f} meters")
            else:
                messagebox.showerror("Error", "Scale not set. Please set the scale first.")

        self.canvas.delete(self.line)
        self.line = None

if __name__ == "__main__":
    root = tk.Tk()
    app = RangefinderApp(root)
    root.mainloop()