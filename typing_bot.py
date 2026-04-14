# Human-like Typing Bot

import time
import random
from pynput.keyboard import Controller, Key
from config import TYPING_SPEED, DISPLAY


class TypingBot:
    """Handles human-like keyboard typing"""
    
    def __init__(self):
        """Initialize the typing bot"""
        self.keyboard = Controller()
        self.chars_typed = 0
        self.start_time = None
        
        if DISPLAY['verbose']:
            print("✓ Typing Bot initialized")
    
    def _get_random_delay(self):
        """
        Get a random typing delay that looks human-like
        Returns:
            Delay in seconds
        """
        random_val = random.random()
        
        # Word pause (slightly longer pause between words)
        if random_val < TYPING_SPEED['word_pause_chance']:
            return random.uniform(
                TYPING_SPEED['word_pause_min'],
                TYPING_SPEED['word_pause_max']
            )
        # Micro pause (quick pause for natural rhythm)
        elif random_val < (TYPING_SPEED['word_pause_chance'] + 
                          TYPING_SPEED['micro_pause_chance']):
            return random.uniform(
                TYPING_SPEED['micro_pause_min'],
                TYPING_SPEED['micro_pause_max']
            )
        # Normal typing speed
        else:
            return random.uniform(
                TYPING_SPEED['min_delay'],
                TYPING_SPEED['max_delay']
            )
    
    def type_character(self, char):
        """
        Type a single character with proper delays
        Args:
            char: Character to type
        Returns:
            True if successful, False otherwise
        """
        try:
            # Get delay
            delay = self._get_random_delay()
            time.sleep(delay)
            
            # Type the character
            if char == ' ':
                self.keyboard.press(Key.space)
                self.keyboard.release(Key.space)
            elif char == '\n':
                self.keyboard.press(Key.enter)
                self.keyboard.release(Key.enter)
            elif char == '\t':
                self.keyboard.press(Key.tab)
                self.keyboard.release(Key.tab)
            else:
                self.keyboard.type(char)
            
            self.chars_typed += 1
            return True
            
        except Exception as e:
            print(f"❌ Error typing character '{char}': {e}")
            return False
    
    def type_text(self, text, show_progress=True):
        """
        Type a full text string with human-like timing
        Args:
            text: Text to type
            show_progress: Show progress updates
        Returns:
            Number of characters typed successfully
        """
        if not text:
            print("⚠️ No text to type")
            return 0
        
        self.chars_typed = 0
        self.start_time = time.time()
        total_chars = len(text)
        
        print(f"\n⌨️  Starting to type {total_chars} characters...")
        print(f"🎯 Speed: {TYPING_SPEED['min_delay']:.2f}s - {TYPING_SPEED['max_delay']:.2f}s per char")
        
        for i, char in enumerate(text):
            if not self.type_character(char):
                print(f"\n⚠️ Stopped at character {i+1}/{total_chars}")
                break
            
            # Show progress
            if show_progress:
                if (i + 1) % 50 == 0:
                    wpm = self._calculate_wpm(i + 1)
                    print(f"  📝 {i + 1}/{total_chars} chars typed | ⚡ {wpm:.0f} WPM")
        
        elapsed = time.time() - self.start_time
        wpm = self._calculate_wpm(self.chars_typed)
        
        print(f"\n✅ Typing completed!")
        print(f"   📊 Typed: {self.chars_typed}/{total_chars} characters")
        print(f"   ⏱️  Time: {elapsed:.1f} seconds")
        print(f"   ⚡ Speed: {wpm:.0f} WPM (words per minute)")
        
        return self.chars_typed
    
    def _calculate_wpm(self, chars_typed):
        """
        Calculate Words Per Minute
        Args:
            chars_typed: Number of characters typed
        Returns:
            WPM value
        """
        if self.start_time is None:
            return 0
        
        elapsed = time.time() - self.start_time
        if elapsed < 0.1:  # Avoid division by very small numbers
            return 0
        
        # Standard is 5 characters per word
        words = chars_typed / 5
        minutes = elapsed / 60
        
        return words / minutes if minutes > 0 else 0
    
    def wait_for_focus(self, timeout=10):
        """
        Wait for user to focus on the typing area
        Args:
            timeout: Maximum time to wait
        Returns:
            True if input is ready
        """
        print(f"\n⏳ Click on the Monkeytype input area to start typing...")
        print(f"   (Waiting up to {timeout} seconds...)")
        
        start = time.time()
        while time.time() - start < timeout:
            try:
                # Keep monitoring - user will click to focus
                time.sleep(0.5)
            except KeyboardInterrupt:
                print("\n🛑 Typing cancelled by user")
                return False
        
        return True
    
    def type_with_warm_up(self, text, warm_up_chars=5):
        """
        Type with a warm-up period (slower at start, faster later)
        Args:
            text: Text to type
            warm_up_chars: Number of chars before reaching normal speed
        Returns:
            Number of characters typed
        """
        if not text:
            return 0
        
        self.chars_typed = 0
        self.start_time = time.time()
        
        print(f"\n⌨️ Starting typing with warm-up...")
        
        for i, char in enumerate(text):
            # Warm-up period - slightly slower
            if i < warm_up_chars:
                warm_up_delay = TYPING_SPEED['min_delay'] * 2
                time.sleep(warm_up_delay)
            
            if not self.type_character(char):
                break
            
            if (i + 1) % 50 == 0:
                wpm = self._calculate_wpm(i + 1)
                print(f"  📝 {i + 1} chars | ⚡ {wpm:.0f} WPM")
        
        elapsed = time.time() - self.start_time
        wpm = self._calculate_wpm(self.chars_typed)
        
        print(f"\n✅ Typing completed!")
        print(f"   📊 {self.chars_typed} characters in {elapsed:.1f}s")
        print(f"   ⚡ {wpm:.0f} WPM")
        
        return self.chars_typed
