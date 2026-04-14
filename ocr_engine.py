# OCR Engine for text detection from screen regions
# Supports both Tesseract and EasyOCR with automatic fallback

import cv2
import numpy as np
from PIL import ImageGrab, Image
import time
import os
import subprocess
import sys

from config import OCR, DISPLAY, TEXT_DETECTION, SCREEN_REGION

# Try to import Tesseract
try:
    import pytesseract
    TESSERACT_AVAILABLE = False
    
    # Configure Tesseract path for Windows
    tesseract_paths = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    ]
    
    for path in tesseract_paths:
        if os.path.exists(path):
            pytesseract.pytesseract.pytesseract_cmd = path
            TESSERACT_AVAILABLE = True
            break
except:
    TESSERACT_AVAILABLE = False

# Try to import EasyOCR
try:
    import easyocr
    EASYOCR_AVAILABLE = True
except ImportError:
    EASYOCR_AVAILABLE = False


class OCREngine:
    """Handles OCR detection from specific screen regions
    
    Supports:
    1. Tesseract (if installed) - Fastest
    2. EasyOCR (Python-only) - Fallback, automatically installs if needed
    """
    
    def __init__(self):
        """Initialize OCR Engine with best available method"""
        self.last_captured = None
        self.last_text = ""
        self.reader = None
        self.method = None
        
        # Determine which OCR method to use
        if TESSERACT_AVAILABLE:
            self.method = "tesseract"
            if DISPLAY['verbose']:
                print("✓ OCR Engine initialized (Tesseract)")
        else:
            # Try to use EasyOCR
            print("✓ OCR Engine initialized")
            
            # Check and install EasyOCR if needed
            if not EASYOCR_AVAILABLE:
                self._install_easyocr()
            
            # Initialize if available
            if self.reader is None:
                self._init_easyocr()
            
            if self.reader is not None:
                self.method = "easyocr"
            else:
                print("⚠️ Warning: No OCR engine available")
        
        if DISPLAY['verbose'] and self.method:
            print(f"✓ Using {self.method} for text detection")
    
    def _install_easyocr(self):
        """Auto-install EasyOCR if not available"""
        global EASYOCR_AVAILABLE
        
        try:
            print("\n📦 Setting up EasyOCR (one-time setup)...")
            print("   Installing Python OCR library...")
            
            # Install via pip
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", "-q", "easyocr"
            ])
            
            print("✅ EasyOCR installed successfully!")
            EASYOCR_AVAILABLE = True
            
        except Exception as e:
            print(f"⚠️ Failed to install EasyOCR: {e}")
            EASYOCR_AVAILABLE = False
    
    def _init_easyocr(self):
        """Initialize EasyOCR reader"""
        try:
            # Import easyocr fresh (after auto-install)
            import easyocr
            print("🔄 Loading OCR models (first use only, may take 1-2 min)...")
            self.reader = easyocr.Reader(['en'], gpu=False, verbose=False)
            print("✓ OCR models loaded - ready to detect text!")
        except Exception as e:
            print(f"⚠️ Error initializing EasyOCR: {e}")
            self.reader = None
    
    def capture_screen_region(self, region=None):
        """
        Capture a specific region of the screen
        Args:
            region: Dict with 'left', 'top', 'width', 'height'
        Returns:
            PIL Image object
        """
        if region is None:
            region = SCREEN_REGION
        
        try:
            # Calculate coordinates for ImageGrab
            left = region['left']
            top = region['top']
            right = left + region['width']
            bottom = top + region['height']
            
            # Capture the region
            screenshot = ImageGrab.grab(bbox=(left, top, right, bottom))
            self.last_captured = screenshot
            
            if DISPLAY['verbose']:
                print(f"📸 Screen region captured: {region['width']}x{region['height']}")
            
            return screenshot
            
        except Exception as e:
            print(f"❌ Error capturing screen: {e}")
            return None
    
    def preprocess_image(self, image):
        """
        Preprocess image for better OCR accuracy
        Args:
            image: PIL Image or numpy array
        Returns:
            Processed image as numpy array
        """
        try:
            # Convert PIL to numpy array if needed
            if isinstance(image, Image.Image):
                img_array = np.array(image)
            else:
                img_array = image
            
            # Convert to grayscale if enabled
            if OCR['grayscale'] and len(img_array.shape) == 3:
                img_array = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            
            # Resize image for better OCR
            if OCR['resize_factor'] > 1:
                height, width = img_array.shape[:2]
                new_width = int(width * OCR['resize_factor'])
                new_height = int(height * OCR['resize_factor'])
                img_array = cv2.resize(img_array, (new_width, new_height), 
                                      interpolation=cv2.INTER_CUBIC)
            
            # Apply threshold if enabled
            if OCR['threshold']:
                if len(img_array.shape) == 3:
                    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
                else:
                    gray = img_array
                _, img_array = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
            
            # Denoise
            if len(img_array.shape) == 2:
                img_array = cv2.fastNlMeansDenoising(img_array, h=10)
            else:
                img_array = cv2.fastNlMeansDenoisingColored(img_array, h=10)
            
            return img_array
            
        except Exception as e:
            if DISPLAY['verbose']:
                print(f"⚠️ Image preprocessing skipped ({e})")
            # Return original if processing fails
            if isinstance(image, Image.Image):
                return np.array(image)
            return image
    
    def extract_text(self, image=None):
        """
        Extract text from image using best available OCR
        Args:
            image: PIL Image (if None, uses last captured)
        Returns:
            Detected text as string
        """
        try:
            if image is None:
                image = self.last_captured
            
            if image is None:
                print("❌ No image to process")
                return ""
            
            # Preprocess the image
            processed = self.preprocess_image(image)
            
            if processed is None:
                return ""
            
            # Use appropriate OCR method
            if self.method == "tesseract":
                text = self._extract_tesseract(processed)
            elif self.method == "easyocr":
                text = self._extract_easyocr(image)
            else:
                print("❌ No OCR method available")
                return ""
            
            # Clean up the text
            text = text.strip()
            self.last_text = text
            
            if DISPLAY['show_detected_text']:
                print(f"📝 Detected text length: {len(text)} characters")
                if DISPLAY['verbose']:
                    print(f"📖 Text: {text[:100]}...")
                    if len(text) > 100:
                        print(f"    ... (total {len(text)} chars)")
            
            return text
            
        except Exception as e:
            print(f"❌ Error extracting text: {e}")
            return ""
    
    def _extract_tesseract(self, image):
        """Extract text using Tesseract"""
        try:
            import pytesseract
            config = OCR['config']
            text = pytesseract.image_to_string(image, config=config)
            return text
        except Exception as e:
            if DISPLAY['verbose']:
                print(f"⚠️ Tesseract failed: {e}")
                print("   Falling back to EasyOCR...")
            self.method = "easyocr"
            if not self.reader:
                self._init_easyocr()
            if isinstance(image, np.ndarray):
                return self._extract_easyocr(Image.fromarray(image.astype('uint8')))
            return ""
    
    def _extract_easyocr(self, image):
        """Extract text using EasyOCR"""
        try:
            if not self.reader:
                self._init_easyocr()
            
            if not self.reader:
                return ""
            
            # Convert PIL to numpy if needed
            if isinstance(image, Image.Image):
                img_array = np.array(image)
            else:
                img_array = image
            
            # Run OCR
            results = self.reader.readtext(img_array, detail=0)
            
            # Join all detected text
            text = " ".join(results)
            return text
            
        except Exception as e:
            print(f"❌ EasyOCR error: {e}")
            return ""
    
    def capture_and_extract(self, region=None):
        """
        Capture screen region and extract text in one call
        Args:
            region: Screen region to capture
        Returns:
            Detected text
        """
        screenshot = self.capture_screen_region(region)
        if screenshot:
            return self.extract_text(screenshot)
        return ""
    
    def save_screenshot(self, filename="captured_text.png"):
        """Save the last captured screenshot for debugging"""
        try:
            if self.last_captured:
                self.last_captured.save(filename)
                if DISPLAY['verbose']:
                    print(f"💾 Screenshot saved: {filename}")
                return True
        except Exception as e:
            print(f"❌ Error saving screenshot: {e}")
        return False
    
    def get_words_list(self, text):
        """
        Convert detected text to list of words
        Args:
            text: Text string
        Returns:
            List of words
        """
        if not text:
            return []
        
        # Split by newlines and spaces, filter empty strings
        words = []
        for line in text.split('\n'):
            words.extend([w for w in line.split() if w])
        
        return words

