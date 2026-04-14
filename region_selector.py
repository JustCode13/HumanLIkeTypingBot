# Region Selector - Let user click and drag to select text area on screen

import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk, ImageGrab
import threading

class RegionSelectorGUI:
    """
    Interactive GUI to select screen region by clicking and dragging
    Shows live screen preview and lets user choose text area
    """
    
    def __init__(self, root):
        self.root = root
        self.root.title("Select Text Area")
        self.root.geometry("1000x700")
        
        # Store selection
        self.start_x = None
        self.start_y = None
        self.end_x = None
        self.end_y = None
        self.selected_region = None
        self.selection_complete = False
        
        # Canvas for drawing
        self.canvas = tk.Canvas(root, bg='gray', cursor='crosshair')
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind('<Button-1>', self.on_canvas_press)
        self.canvas.bind('<B1-Motion>', self.on_canvas_drag)
        self.canvas.bind('<ButtonRelease-1>', self.on_canvas_release)
        
        # Instructions label
        self.instruction_label = tk.Label(
            root, 
            text="📍 Click and drag on the screen to select the text area (the words you need to type)",
            bg='lightblue',
            pady=10,
            font=('Arial', 11)
        )
        self.instruction_label.pack(side=tk.TOP, fill=tk.X)
        
        # Info label
        self.info_label = tk.Label(
            root,
            text="Loading screen...",
            bg='lightyellow',
            pady=5,
            font=('Arial', 10)
        )
        self.info_label.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Load screen image in background
        thread = threading.Thread(target=self.load_screen_image)
        thread.daemon = True
        thread.start()
        
        self.rectangle = None
        
    def load_screen_image(self):
        """Load screenshot from screen"""
        try:
            # Get full screen screenshot
            screenshot = ImageGrab.grab()
            
            # Resize to fit in window if too large
            max_width = 1000
            max_height = 650
            screenshot.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
            
            # Store original dimensions for coordinate conversion
            self.screen_width, self.screen_height = screenshot.size
            self.canvas.config(width=self.screen_width, height=self.screen_height)
            
            # Convert to PhotoImage
            self.screenshot_tk = ImageTk.PhotoImage(screenshot)
            self.screenshot_pil = screenshot
            
            # Display on canvas
            self.canvas.delete('all')
            self.canvas.create_image(0, 0, image=self.screenshot_tk, anchor=tk.NW)
            
            self.info_label.config(text="Screen loaded. Click and drag to select text area.")
            
        except Exception as e:
            self.info_label.config(text=f"Error loading screen: {e}")
    
    def on_canvas_press(self, event):
        """Mouse button pressed"""
        self.start_x = event.x
        self.start_y = event.y
        
        # Remove old rectangle if exists
        if self.rectangle:
            self.canvas.delete(self.rectangle)
    
    def on_canvas_drag(self, event):
        """Mouse dragging - show selection rectangle"""
        if self.start_x and self.start_y:
            # Delete old rectangle
            if self.rectangle:
                self.canvas.delete(self.rectangle)
            
            # Redraw screenshot (clear previous rectangle)
            if hasattr(self, 'screenshot_tk'):
                self.canvas.create_image(0, 0, image=self.screenshot_tk, anchor=tk.NW)
            
            # Draw new rectangle
            self.rectangle = self.canvas.create_rectangle(
                self.start_x, self.start_y,
                event.x, event.y,
                outline='red', width=3,
                fill='red', stipple='gray50'
            )
            
            # Show coordinates
            width = abs(event.x - self.start_x)
            height = abs(event.y - self.start_y)
            self.info_label.config(
                text=f"Selection: {width}x{height} pixels | Start: ({self.start_x}, {self.start_y})"
            )
    
    def on_canvas_release(self, event):
        """Mouse button released - finalize selection"""
        self.end_x = event.x
        self.end_y = event.y
        
        # Calculate actual region (handle drag direction)
        x1 = min(self.start_x, self.end_x)
        y1 = min(self.start_y, self.end_y)
        x2 = max(self.start_x, self.end_x)
        y2 = max(self.start_y, self.end_y)
        
        width = x2 - x1
        height = y2 - y1
        
        if width < 50 or height < 30:
            self.info_label.config(text="❌ Selection too small! Try again.")
            return
        
        # Save region
        self.selected_region = {
            'left': x1,
            'top': y1,
            'width': width,
            'height': height
        }
        
        # Show confirmation
        self.info_label.config(
            text=f"✅ Selected! Region: left={x1}, top={y1}, width={width}, height={height} | Press ENTER to confirm or click to re-select",
            bg='lightgreen'
        )
        
        # Bind Enter key to confirm
        self.root.bind('<Return>', lambda e: self.confirm_selection())
        
        # Highlight selection with thicker rectangle
        self.rectangle = self.canvas.create_rectangle(
            x1, y1, x2, y2,
            outline='lime', width=5
        )
    
    def confirm_selection(self):
        """User confirmed selection"""
        if self.selected_region:
            self.selection_complete = True
            self.root.quit()
        else:
            messagebox.showwarning("No Selection", "Please select a region first!")
    
    def get_selected_region(self):
        """Return selected region coordinates"""
        return self.selected_region

def open_region_selector():
    """
    Main function to open region selector
    Returns selected region or None if cancelled
    """
    root = tk.Tk()
    gui = RegionSelectorGUI(root)
    
    root.mainloop()
    
    if gui.selection_complete:
        region = gui.get_selected_region()
        print("\nRegion selected!")
        print(f"  Left: {region['left']}, Top: {region['top']}")
        print(f"  Width: {region['width']}, Height: {region['height']}")
        return region
    else:
        print("Selection cancelled")
        return None

if __name__ == "__main__":
    region = open_region_selector()
    if region:
        print(f"Selected region: {region}")
