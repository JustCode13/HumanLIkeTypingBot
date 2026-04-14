# Chrome Window Manager - Opens Chrome in side window for easy access

import subprocess
import time
import os
import sys
from PIL import ImageGrab
import pygetwindow as gw

def get_screen_dimensions():
    """Get screen resolution"""
    screenshot = ImageGrab.grab()
    return screenshot.width, screenshot.height

def find_chrome_executable():
    """Find Chrome executable on Windows"""
    # Common Chrome installation paths on Windows
    possible_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expanduser(r"~\AppData\Local\Google\Chrome\Application\chrome.exe"),
    ]
    
    # Try each path
    for path in possible_paths:
        if os.path.exists(path):
            return path
    
    # If not found in standard locations, try to use 'chrome' command
    try:
        result = subprocess.run(["where", "chrome"], capture_output=True, text=True)
        if result.returncode == 0:
            return result.stdout.strip()
    except:
        pass
    
    return None

def open_chrome_side_window(url):
    """
    Open Chrome in a side window (not fullscreen)
    Takes up right half of screen, leaves left half for other apps
    """
    screen_width, screen_height = get_screen_dimensions()
    
    # Calculate window size: 50% of screen width, full height
    window_width = screen_width // 2
    window_height = screen_height
    window_x = screen_width // 2  # Start at middle of screen
    window_y = 0
    
    print(f"\n🌐 OPENING CHROME IN SIDE WINDOW")
    print(f"   Screen: {screen_width}x{screen_height}")
    print(f"   Window size: {window_width}x{window_height}")
    print(f"   Position: ({window_x}, {window_y})")
    
    # Find Chrome executable
    chrome_path = find_chrome_executable()
    
    if not chrome_path:
        print(f"❌ Chrome not found on system")
        print(f"   Please install Google Chrome from: https://google.com/chrome")
        return None
    
    try:
        # Chrome arguments
        chrome_args = [
            chrome_path,
            f"--window-position={window_x},{window_y}",
            f"--window-size={window_width},{window_height}",
            "--no-first-run",
            "--no-default-browser-check",
            url
        ]
        
        print(f"   Using Chrome at: {chrome_path}")
        
        # Try to open Chrome
        process = subprocess.Popen(chrome_args)
        print(f"✓ Chrome opened with PID {process.pid}")
        time.sleep(1)  # Give Chrome a moment to start
        return process
        
    except Exception as e:
        print(f"⚠️  Could not open Chrome with position args: {e}")
        print("   Trying standard open...")
        
        try:
            # Fallback: just open Chrome normally without positioning
            process = subprocess.Popen([chrome_path, url])
            print(f"✓ Chrome opened (standard mode)")
            print(f"   Please manually resize Chrome to right half of screen")
            time.sleep(1)
            return process
        except Exception as e2:
            print(f"❌ Could not open Chrome: {e2}")
            return None

def resize_chrome_window():
    """Try to resize Chrome window to side position"""
    try:
        # Wait a moment for Chrome to open
        time.sleep(3)
        
        # Try to find Chrome window
        chrome_windows = gw.getWindowsWithTitle('Chrome')
        
        if chrome_windows:
            window = chrome_windows[0]
            screen_width, screen_height = get_screen_dimensions()
            
            # Resize to right half
            window_width = screen_width // 2
            window_x = screen_width // 2
            
            print(f"   Resizing Chrome window...")
            window.moveTo(window_x, 0)
            window.resizeTo(window_width, screen_height)
            print(f"   ✓ Window resized to side position")
            return True
    except Exception as e:
        print(f"   Note: Could not auto-resize window ({e})")
        print(f"   Please resize Chrome to right half of screen manually")
        return False

if __name__ == "__main__":
    # Test
    process = open_chrome_side_window("https://monkeytype.com")
    if process:
        resize_chrome_window()
        time.sleep(2)
        print("\n✓ Chrome is ready!")
        print("   Resize it to take right half of screen if needed")
        print("   VS Code terminal should be visible on left")
