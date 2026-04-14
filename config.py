# Configuration for OCR Typing Bot

# Screen Region Settings (Coordinates for the area where text appears)
# For Monkeytype, these should capture the words display area
SCREEN_REGION = {
    'left': 200,      # Left edge of the region (adjust based on your screen)
    'top': 400,       # Top edge of the region
    'width': 1000,     # Width of the region
    'height': 600,    # Height of the region
}

# Typing Speed Settings
TYPING_SPEED = {
    'min_delay': 0.02,        # Minimum delay between characters (seconds)
    'max_delay': 0.05,        # Maximum delay between characters
    'word_pause_chance': 0.03, # 3% chance of word pause
    'word_pause_min': 0.15,   # Min word pause duration
    'word_pause_max': 0.30,   # Max word pause duration
    'micro_pause_chance': 0.02, # 2% chance of micro pause
    'micro_pause_min': 0.05,  # Min micro pause
    'micro_pause_max': 0.10,  # Max micro pause
}

# OCR Settings
OCR = {
    'language': 'eng',           # Tesseract language
    'config': '--psm 6',         # Page Segmentation Mode
    'grayscale': True,           # Convert to grayscale before OCR
    'resize_factor': 2.0,        # Enlarge image before OCR
    'threshold': True,           # Apply threshold
}

# Display Settings
DISPLAY = {
    'show_screenshot': True,  # Show captured screenshot for debugging
    'show_detected_text': True, # Show detected text
    'verbose': True,           # Print detailed output
}

# Monkeytype Settings
MONKEYTYPE = {
    'url': 'https://monkeytype.com/',
    'wait_time': 5,  # Time to wait for page to load
}

# Precision Settings
TEXT_DETECTION = {
    'min_confidence': 50,  # Minimum confidence for character detection (0-100)
}
