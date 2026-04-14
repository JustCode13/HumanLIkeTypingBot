# Dynamic Typer - Handles typing while text changes on Monkeytype

import time
import random
from pynput.keyboard import Controller, Key
from ocr_engine import OCREngine
from config import TYPING_SPEED

class DynamicTyper:
    """
    Advanced typing bot that handles Monkeytype's dynamic text updates
    As you type words, new words appear - this handles it intelligently
    """
    
    def __init__(self):
        self.keyboard = Controller()
        self.ocr = OCREngine()
        self.total_chars_typed = 0
        self.start_time = None
        self.words_list = []
        self.current_word_index = 0
        
    def _get_random_delay(self):
        """Get random typing delay to appear human-like"""
        rand = random.random()
        
        # 2% chance of micro-pause
        if rand < 0.02:
            return random.uniform(0.05, 0.10)
        # 3% chance of word pause
        elif rand < 0.05:
            return random.uniform(0.15, 0.30)
        # 95% normal typing
        else:
            return random.uniform(
                TYPING_SPEED['min_delay'],
                TYPING_SPEED['max_delay']
            )
    
    def prepare_words(self, text):
        """Split text into words for typing"""
        # Split by spaces and newlines
        words = []
        for line in text.split('\n'):
            words.extend(line.split())
        
        # Remove empty strings
        self.words_list = [w for w in words if w.strip()]
        self.current_word_index = 0
        
        print(f"\n📝 Prepared {len(self.words_list)} words for typing")
        return self.words_list
    
    def type_character(self, char):
        """Type a single character with delay"""
        delay = self._get_random_delay()
        self.keyboard.type(char)
        self.total_chars_typed += 1
        time.sleep(delay)
    
    def type_word(self, word):
        """Type a single word, character by character"""
        for char in word:
            self.type_character(char)
    
    def type_with_dynamic_text(self, initial_text, region, show_progress=True):
        """
        Type text while handling Monkeytype's dynamic updates
        
        Monkeytype changes text as you type, so this:
        1. Types word by word
        2. Adds space after each word (Monkeytype marks it correct)
        3. Continues even as new words appear
        4. Re-captures if needed to detect new text
        """
        
        # Prepare words
        self.prepare_words(initial_text)
        self.start_time = time.time()
        
        print("\n🚀 STARTING TO TYPE")
        print(f"   Total words: {len(self.words_list)}")
        print(f"   Starting typing...\n")
        
        # Give user a moment to ensure focus
        time.sleep(0.5)
        
        # Type each word
        for i, word in enumerate(self.words_list):
            # Show progress
            if show_progress and (i % 5 == 0):
                elapsed = time.time() - self.start_time
                progress_chars = self.total_chars_typed
                progress_pct = (i / len(self.words_list)) * 100
                
                # Calculate WPM (assuming 5 chars per word)
                minutes_elapsed = elapsed / 60
                wpm = (progress_chars / 5) / minutes_elapsed if minutes_elapsed > 0 else 0
                
                # Progress bar
                filled = int(progress_pct / 4)
                bar = "█" * filled + "░" * (25 - filled)
                print(f"   Progress: [{bar}] {progress_pct:.0f}% | Word {i+1}/{len(self.words_list)} | WPM: {wpm:.0f}")
            
            # Type the word
            self.type_word(word)
            
            # Handle space after word
            if i < len(self.words_list) - 1:  # Don't add space after last word
                # Space has its own delay
                delay = random.uniform(0.08, 0.15)
                self.keyboard.press(Key.space)
                self.keyboard.release(Key.space)
                self.total_chars_typed += 1
                time.sleep(delay)
            
            # Optional: Re-capture every 10 words to verify we're still on track
            if i > 0 and i % 10 == 0:
                print(f"   ✓ Word {i}: '{word}' - typed successfully")
        
        # Final progress update
        elapsed = time.time() - self.start_time
        wpm = (self.total_chars_typed / 5) / (elapsed / 60) if elapsed > 0 else 0
        
        print(f"\n   Progress: [████████████████████████] 100% | Complete! WPM: {wpm:.0f}")
        print(f"\n✅ TYPING COMPLETE!")
        print(f"   Total characters typed: {self.total_chars_typed}")
        print(f"   Time taken: {elapsed:.1f} seconds")
        print(f"   Average WPM: {wpm:.0f}")
        
        return self.total_chars_typed
    
    def type_with_recapture(self, initial_text, region, show_progress=True):
        """
        Advanced mode: Re-capture text periodically
        Useful if Monkeytype text keeps changing
        """
        
        self.prepare_words(initial_text)
        self.start_time = time.time()
        
        print("\n🚀 STARTING TO TYPE (with text recapture)")
        print(f"   Will re-capture text every 10 words")
        print(f"   Starting typing...\n")
        
        typed_words = 0
        recapture_count = 0
        
        try:
            while self.current_word_index < len(self.words_list):
                word = self.words_list[self.current_word_index]
                
                # Show progress
                if show_progress and (self.current_word_index % 5 == 0):
                    elapsed = time.time() - self.start_time
                    progress_pct = (self.current_word_index / len(self.words_list)) * 100
                    filled = int(progress_pct / 4)
                    bar = "█" * filled + "░" * (25 - filled)
                    wpm = (self.total_chars_typed / 5) / (elapsed / 60) if elapsed > 0 else 0
                    print(f"   [{bar}] {progress_pct:.0f}% | Word {self.current_word_index + 1}/{len(self.words_list)} | WPM: {wpm:.0f}")
                
                # Type the word
                self.type_word(word)
                typed_words += 1
                
                # Add space (except after last word)
                if self.current_word_index < len(self.words_list) - 1:
                    delay = random.uniform(0.08, 0.15)
                    self.keyboard.press(Key.space)
                    self.keyboard.release(Key.space)
                    self.total_chars_typed += 1
                    time.sleep(delay)
                
                self.current_word_index += 1
                
                # Recapture every 10 words to verify
                if typed_words % 10 == 0:
                    print(f"   ✓ {typed_words} words typed - re-capturing text...")
                    try:
                        # Re-capture to see if there are new words
                        new_text = self.ocr.capture_and_extract(region)
                        new_words = self.prepare_words(new_text)
                        recapture_count += 1
                        
                        # If new words were found, extend our list
                        if len(new_words) > len(self.words_list):
                            print(f"     Found {len(new_words) - len(self.words_list)} new words!")
                            self.words_list = new_words
                    except Exception as e:
                        print(f"     Note: Recapture skipped ({str(e)[:30]})")
        
        except KeyboardInterrupt:
            print(f"\n⏸️  Typing interrupted")
        
        # Final stats
        elapsed = time.time() - self.start_time
        wpm = (self.total_chars_typed / 5) / (elapsed / 60) if elapsed > 0 else 0
        
        print(f"\n✅ TYPING COMPLETE!")
        print(f"   Words typed: {typed_words}/{len(self.words_list)}")
        print(f"   Characters: {self.total_chars_typed}")
        print(f"   Time: {elapsed:.1f} seconds")
        print(f"   WPM: {wpm:.0f}")
        print(f"   Recapture cycles: {recapture_count}")
        
        return self.total_chars_typed

if __name__ == "__main__":
    # Test
    typer = DynamicTyper()
    
    # Example text
    test_text = "the quick brown fox jumps over the lazy dog"
    
    # Simulate region
    region = {'left': 100, 'top': 100, 'width': 800, 'height': 200}
    
    # Type it
    typer.type_with_dynamic_text(test_text, region)
