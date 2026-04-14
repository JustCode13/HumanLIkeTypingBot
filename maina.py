# OCR Typing Bot - Main Entry Point (INTERACTIVE VERSION)
# This program:
# 1. Opens Chrome in a SIDE WINDOW (so you see terminal too!)
# 2. Lets you SELECT the text area with your MOUSE
# 3. Types DYNAMICALLY as Monkeytype text changes

import time
import webbrowser
import os
import subprocess
from ocr_engine import OCREngine
from typing_bot import TypingBot
from dynamic_typer import DynamicTyper
from chrome_launcher import open_chrome_side_window
from region_selector import open_region_selector
from config import (SCREEN_REGION, DISPLAY, MONKEYTYPE, 
                    TYPING_SPEED, OCR)


def print_banner():
    """Print welcome banner"""
    print("\n")
    print("=" * 70)
    print(" " * 15 + "🤖 OCR TYPING BOT FOR MONKEYTYPE 🤖")
    print("=" * 70)
    print("\n✨ Features:")
    print("   • Captures text from Monkeytype using OCR")
    print("   • Types text automatically with human-like speed")
    print("   • Detects and processes text from screen region")
    print("\n" + "=" * 70 + "\n")


def print_instructions():
    """Print setup instructions"""
    print("\n📋 SETUP & FEATURES GUIDE")
    print("=" * 70)
    
    print("\n🆕 INTERACTIVE MODE (NEW & BEST!):")
    print("-" * 70)
    print("Option 1: Interactive Bot")
    print("\nHow it works:")
    print("  1. Opens Chrome on RIGHT side of your screen")
    print("  2. VS Code terminal stays on LEFT side")
    print("  3. You see a screenshot of your screen")
    print("  4. Click and drag to SELECT the text area (words you need to type)")
    print("  5. Bot extracts text from your selection")
    print("  6. Bot types dynamically as Monkeytype changes the text")
    print("\nBenefits:")
    print("  ✓ Super easy - just click to select!")
    print("  ✓ No manual coordinate entry")
    print("  ✓ Handles dynamic text changes perfectly")
    print("  ✓ See both terminal and Chrome at same time")
    print("  ✓ Works with any screen size")
    print("  ✓ Most reliable method!")
    
    print("\n" + "-" * 70)
    print("\n📺 CLASSIC MODE (Auto-Calibration):")
    print("-" * 70)
    print("Option 2: Auto-Calibrate")
    print("  • Program automatically finds text region")
    print("  • Tries 5 different areas")
    print("  • Picks the best one")
    print("  • Saves coordinates")
    print("  • Takes ~20 seconds")
    
    print("\nOption 3: Simple Bot")
    print("  • Uses auto-calibrated region")
    print("  • Opens Monkeytype")
    print("  • Types automatically")
    print("  • Fast and straightforward")
    
    print("\n" + "=" * 70)
    print("\n⚙️  CONFIGURATION:")
    print("-" * 70)
    print("You can customize:")
    print("  • TYPING_SPEED: How fast/slow to type (edit config.py)")
    print("  • OCR settings: Text detection quality")
    print("  • SCREEN_REGION: Text area coordinates (auto-detected!)")
    
    print("\n" + "=" * 70)
    print("\n🐛 TROUBLESHOOTING:")
    print("-" * 70)
    print("\nProblem: Selection too small/large")
    print("  → Click and drag more carefully in interactive mode")
    
    print("\nProblem: Text not detected")
    print("  → Make sure you're selecting the actual text area")
    print("  → Include the words you need to type in your selection")
    
    print("\nProblem: Typing in wrong place")
    print("  → Click Monkeytype input box before bot starts typing")
    
    print("\nProblem: Typing too fast/slow")
    print("  → Edit config.py and change TYPING_SPEED values")
    
    print("\n" + "=" * 70)
    print("\n💡 TIPS:")
    print("-" * 70)
    print("1. Use INTERACTIVE MODE (Option 1) - it's the best!")
    print("2. Select the text area carefully by clicking and dragging")
    print("3. Make sure to press ENTER to confirm your selection")
    print("4. Let the terminal stay visible while typing")
    print("5. Watch the progress bar to see typing speed")
    print("6. Check Monkeytype accuracy ratio after typing")
    
    print("\n" + "=" * 70 + "\n")


def print_current_config():
    """Print current configuration"""
    print("⚙️  CURRENT CONFIGURATION:")
    print("-" * 70)
    print(f"Screen Region:")
    print(f"  Left: {SCREEN_REGION['left']}, Top: {SCREEN_REGION['top']}")
    print(f"  Width: {SCREEN_REGION['width']}, Height: {SCREEN_REGION['height']}")
    print(f"\nTyping Speed:")
    print(f"  Min Delay: {TYPING_SPEED['min_delay']:.2f}s")
    print(f"  Max Delay: {TYPING_SPEED['max_delay']:.2f}s")
    print(f"  WPM Range: ~{int(60 * 5 / TYPING_SPEED['max_delay'])}-{int(60 * 5 / TYPING_SPEED['min_delay'])} words/min")
    print(f"\nOCR Settings:")
    print(f"  Language: {OCR['language']}")
    print(f"  Resize: {OCR['resize_factor']}x")
    print(f"  Grayscale: {OCR['grayscale']}")
    print("\n" + "-" * 70 + "\n")


def auto_detect_region(ocr):
    """Automatically detect the best screen region for text"""
    print("\n🔍 Auto-detecting text regions...")
    print("-" * 70)
    
    # Define regions to try (top-center, center, center-wide, etc.)
    regions_to_try = [
        {'left': 100, 'top': 100, 'width': 1100, 'height': 300, 'name': 'Top (Wide)'},
        {'left': 200, 'top': 150, 'width': 1000, 'height': 250, 'name': 'Top-Center'},
        {'left': 300, 'top': 200, 'width': 900, 'height': 200, 'name': 'Center-Top'},
        {'left': 200, 'top': 250, 'width': 1000, 'height': 300, 'name': 'Center'},
        {'left': 150, 'top': 300, 'width': 1200, 'height': 250, 'name': 'Center (Wide)'},
    ]
    
    results = []
    
    for i, region in enumerate(regions_to_try, 1):
        try:
            screenshot = ocr.capture_screen_region(region)
            text = ocr.extract_text(screenshot)
            text_length = len(text.strip())
            
            if text_length > 0:
                results.append({
                    'region': region,
                    'text': text,
                    'length': text_length,
                    'index': i
                })
                print(f"✅ Region {i} ({region['name']}): {text_length} chars detected")
            else:
                print(f"❌ Region {i} ({region['name']}): No text")
        except Exception as e:
            print(f"⚠️  Region {i}: Error - {str(e)[:40]}")
    
    print("-" * 70)
    
    if results:
        # Sort by text length (more text = better detection)
        best = sorted(results, key=lambda x: x['length'], reverse=True)[0]
        print(f"\n🏆 Best region detected: {best['region']['name']}")
        print(f"   Found {best['length']} characters")
        
        return best
    else:
        print("\n⚠️  No text detected in any region!")
        return None


def calibrate_screen_region():
    """Smart calibration mode - opens Monkeytype and auto-detects region"""
    print("\n🔧 SMART CALIBRATION MODE")
    print("=" * 70)
    print("\n📝 This mode will:")
    print("   1. Open Monkeytype in your browser")
    print("   2. Automatically search for the typing area")
    print("   3. Save the correct coordinates to config.py")
    print("\n⏱️  This takes about 20 seconds...\n")
    
    ocr = OCREngine()
    
    # Step 1: Open Monkeytype
    print("📂 STEP 1: Opening Monkeytype...")
    print("-" * 70)
    print("🌐 Opening Monkeytype in browser...")
    webbrowser.open(MONKEYTYPE['url'])
    print(f"⏳ Waiting {MONKEYTYPE['wait_time']} seconds for page to fully load...")
    time.sleep(MONKEYTYPE['wait_time'])
    
    # Step 2: Auto-detect region
    print("\n📸 STEP 2: Searching for text area...")
    print("-" * 70)
    best_result = auto_detect_region(ocr)
    
    if not best_result:
        print("\n❌ Could not detect text automatically.")
        print("\nTroubleshooting:")
        print("   • Make sure Monkeytype loaded properly")
        print("   • Check if you're on the typing page (with the test words)")
        print("   • Try running calibration again")
        print("   • Or manually edit config.py with your coordinates")
        return False
    
    # Step 3: Confirm and save
    print("\n✅ STEP 3: Confirming detection...")
    print("-" * 70)
    
    region = best_result['region']
    text = best_result['text']
    
    # Save screenshot
    ocr.save_screenshot("calibration_auto_detect.png")
    print("✓ Screenshot saved: calibration_auto_detect.png")
    
    # Show detected text
    print(f"\n📖 Detected text ({len(text)} chars):")
    print("=" * 70)
    print(text[:300] if text else "[No text]")
    if len(text) > 300:
        print(f"... and {len(text) - 300} more characters")
    print("=" * 70)
    
    # Update config
    print("\n💾 STEP 4: Saving coordinates...")
    print("-" * 70)
    
    answer = input("Save these coordinates? (Y/n): ").strip().lower()
    
    if answer == 'n':
        print("❌ Coordinates not saved. Using current config.")
        return False
    
    # Update config.py file
    try:
        with open('config.py', 'r', encoding='utf-8') as f:
            config_content = f.read()
        
        # Find and replace SCREEN_REGION
        old_region = f"""SCREEN_REGION = {{
    'left': {SCREEN_REGION['left']}, 'top': {SCREEN_REGION['top']}, 'width': {SCREEN_REGION['width']}, 'height': {SCREEN_REGION['height']}
}}"""
        
        new_region = f"""SCREEN_REGION = {{
    'left': {region['left']}, 'top': {region['top']}, 'width': {region['width']}, 'height': {region['height']}
}}"""
        
        config_content = config_content.replace(old_region, new_region)
        
        with open('config.py', 'w', encoding='utf-8') as f:
            f.write(config_content)
        
        print(f"✅ Saved new coordinates:")
        print(f"   Left: {region['left']}, Top: {region['top']}")
        print(f"   Width: {region['width']}, Height: {region['height']}")
        print("\n🎉 CALIBRATION COMPLETE!")
        print("\nYou can now run the typing bot (option 2)")
        
        return True
        
    except Exception as e:
        print(f"\n⚠️  Could not save to config.py: {e}")
        print(f"\nManually add this to config.py:")
        print(f"SCREEN_REGION = {{")
        print(f"    'left': {region['left']}, 'top': {region['top']}, 'width': {region['width']}, 'height': {region['height']}")
        print(f"}}")
        return False
    
    print("\n" + "=" * 70 + "\n")


def open_monkeytype():
    """Open Monkeytype in default browser"""
    print("🌐 Opening Monkeytype...")
    webbrowser.open(MONKEYTYPE['url'])
    print(f"✓ Opened {MONKEYTYPE['url']}")
    print(f"⏳ Waiting {MONKEYTYPE['wait_time']} seconds for page to load...\n")
    time.sleep(MONKEYTYPE['wait_time'])


def run_typing_bot_interactive():
    """
    NEW INTERACTIVE MODE:
    1. Opens Chrome in SIDE WINDOW
    2. User SELECTS TEXT AREA with mouse
    3. Bot types DYNAMICALLY as text changes
    """
    
    print("\n" + "=" * 70)
    print("         🤖 INTERACTIVE TYPING BOT (NEW!)")
    print("=" * 70)
    
    # Step 1: Open Chrome in side window
    print("\n📊 STEP 1: Opening Chrome in side window...")
    print("-" * 70)
    print("Chrome will open on RIGHT side of your screen")
    print("VS Code terminal will be visible on LEFT side")
    print("This gives you full visibility of both!\n")
    
    try:
        process = open_chrome_side_window(MONKEYTYPE['url'])
        if not process:
            print("❌ Could not open Chrome")
            return False
        
        # Wait for Chrome to fully load
        print(f"\n⏳ Waiting {MONKEYTYPE['wait_time']} seconds for Monkeytype to load...")
        time.sleep(MONKEYTYPE['wait_time'])
        
    except Exception as e:
        print(f"❌ Error opening Chrome: {e}")
        return False
    
    # Step 2: User selects text area manually
    print("\n🎯 STEP 2: Select the text area with your mouse...")
    print("-" * 70)
    print("A window will show a screenshot of your screen")
    print("Click and drag to select where the words are displayed")
    print("Press ENTER to confirm your selection\n")
    
    time.sleep(2)  # Give user time to read
    
    try:
        selected_region = open_region_selector()
        
        if not selected_region:
            print("❌ No region selected. Aborting.")
            return False
        
    except Exception as e:
        print(f"❌ Error in region selector: {e}")
        return False
    
    # Step 3: Capture text from selected region
    print("\n📸 STEP 3: Capturing text from selected region...")
    print("-" * 70)
    
    ocr = OCREngine()
    
    try:
        text = ocr.capture_and_extract(selected_region)
        
        if not text or len(text.strip()) < 10:
            print(f"❌ No text detected in selected region!")
            print(f"   Got: '{text[:50]}...' ({len(text)} chars)")
            print(f"   Try selecting the region again with Option 2")
            return False
        
        print(f"✅ Text captured successfully!")
        print(f"   Length: {len(text)} characters")
        print(f"   Words: ~{len(text.split())}")
        
        # Show preview
        preview = text[:200].replace('\n', ' ')
        print(f"\n   Preview: {preview}...")
        
    except Exception as e:
        print(f"❌ Error capturing text: {e}")
        return False
    
    # Step 4: Ready to type
    print("\n⚠️  STEP 4: Get ready to type!")
    print("-" * 70)
    print("Make sure:")
    print("  ✓ Monkeytype window is visible (right side of screen)")
    print("  ✓ The input box is in focus (where you type)")  
    print("  ✓ VS Code terminal is visible (left side)")
    print("\nBot will start typing in 5 seconds...")
    print("You can watch both the typing and the terminal progress!")
    print("\nCountdown: 5...")
    time.sleep(1)
    print("          4...")
    time.sleep(1)
    print("          3...")
    time.sleep(1)
    print("          2...")
    time.sleep(1)
    print("          1...")
    time.sleep(1)
    
    # Step 5: Type using dynamic typer
    print("\n" + "=" * 70)
    print("          🚀 TYPING STARTED!")
    print("=" * 70)
    
    typer = DynamicTyper()
    
    try:
        # Use dynamic typing that handles text changes
        chars_typed = typer.type_with_dynamic_text(
            text, 
            selected_region,
            show_progress=True
        )
        
        print("\n" + "=" * 70)
        print("          ✅ TYPING COMPLETE!")
        print("=" * 70)
        
        return True
        
    except KeyboardInterrupt:
        print("\n\n⏸️  Typing interrupted by user")
        return False
    
    except Exception as e:
        print(f"\n\n❌ Error during typing: {e}")
        return False


def run_typing_bot_simple():
    """
    SIMPLE MODE (Old way - for reference)
    Just auto-calibrates and types
    """
    
    print("\n🤖 TYPING BOT MODE (Auto-Calibration)")
    print("=" * 70)
    
    # Open Monkeytype
    print("🌐 Opening Monkeytype...")
    webbrowser.open(MONKEYTYPE['url'])
    print(f"✓ Opened {MONKEYTYPE['url']}")
    print(f"⏳ Waiting {MONKEYTYPE['wait_time']} seconds for page to load...")
    time.sleep(MONKEYTYPE['wait_time'])
    
    # Initialize components
    ocr = OCREngine()
    typing_bot = TypingBot()
    
    # Capture text
    print("\n📸 Capturing text from screen...")
    text = ocr.capture_and_extract()
    
    if not text:
        print("\n❌ No text detected!")
        return False
    
    # Show detected text
    print(f"\n✅ TEXT DETECTED!")
    print(f"   Length: {len(text)} characters")
    print(f"   Words: {len(ocr.get_words_list(text))}")
    
    # Wait for user to focus input
    print(f"\n⚠️  Click Monkeytype input area NOW!")
    print("   (The bot will start typing in 3 seconds)")
    time.sleep(3)
    
    # Type the text
    print("\n" + "=" * 70)
    print("   🚀 TYPING STARTED! Watch Monkeytype...")  
    print("=" * 70)
    chars_typed = typing_bot.type_text(text, show_progress=True)
    print("=" * 70)
    
    if chars_typed > 0:
        print(f"\n✅ TYPING COMPLETE!")
        return True
    else:
        print(f"\n⚠️ No characters were typed")
        return False


def main_menu():
    """Display and handle main menu"""
    calibration_done = False
    
    while True:
        print("\n" + "=" * 70)
        print(" " * 20 + "🎮 MAIN MENU - OCR TYPING BOT")
        print("=" * 70)
        
        print("\n🆕 NEW INTERACTIVE MODE (RECOMMENDED!):")
        print("1. 🖱️  INTERACTIVE BOT (Select region with mouse)")
        print("   └─ Opens Chrome on SIDE (you see terminal + Chrome!)")
        print("      You SELECT text area by clicking & dragging")
        print("      Bot handles DYNAMIC text as Monkeytype changes")
        print("      BEST EXPERIENCE!\n")
        
        print("📺 CLASSIC MODES:")
        print("2. 🔧 CALIBRATE (Auto-find text region)")
        print("   └─ Finds correct text area automatically\n")
        
        print("3. 🤖 RUN BOT (Simple mode)")
        print("   └─ Opens Monkeytype and types (auto-calibrated)\n")
        
        print("📚 HELP:")
        print("4. ⚙️  VIEW CONFIG (Check settings)")
        print("5. 📋 HELP (Setup instructions)")
        print("6. ❌ EXIT (Quit)")
        
        print("\n" + "-" * 70)
        
        choice = input("\nSelect option (1-6): ").strip()
        
        if choice == "1":
            # NEW INTERACTIVE MODE
            result = run_typing_bot_interactive()
            if result:
                print("\n✨ Great! Check your typing accuracy on Monkeytype!")
            
        elif choice == "2":
            # Auto-calibration
            result = calibrate_screen_region()
            if result:
                calibration_done = True
        
        elif choice == "3":
            # Run simple bot
            if not calibration_done:
                print("\n⚠️  Tip: Use interactive mode (Option 1) for best experience!")
            run_typing_bot_simple()
        
        elif choice == "4":
            # View config
            print_current_config()
        
        elif choice == "5":
            # Help
            print_instructions()
        
        elif choice == "6":
            # Exit
            print("\n👋 Goodbye!\n")
            break
        
        else:
            print("\n❌ Invalid option. Please select 1-6.")
        
        if choice in ["1", "2", "3", "4", "5"]:
            input("\nPress Enter to continue...")



def main():
    """Main entry point"""
    print_banner()
    print_instructions()
    
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\n\n🛑 Program interrupted by user")
        print("👋 Goodbye!\n")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()