# main.py
# Human-Like Typing Bot for Monkeytype
# Automatically types text correctly and quickly like a professional

import time
import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from pynput.keyboard import Controller, Key

# ✅ Setup Chrome WebDriver
options = webdriver.ChromeOptions()
options.add_argument('--start-maximized')
options.add_argument('--disable-blink-features=AutomationControlled')

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=options)

# ✅ Open Monkeytype
print("🚀 Opening Monkeytype...")
try:
    driver.get("https://monkeytype.com/")
except Exception as e:
    print(f"Error opening website: {e}")
    driver.quit()
    exit(1)

# ✅ Wait for the page to fully load
wait = WebDriverWait(driver, 10)

# ✅ Function: Get text to type
def get_typing_text():
    """Extract the text that needs to be typed from Monkeytype"""
    try:
        # Wait for the page to fully render
        time.sleep(2)
        
        # Get all word divs - Monkeytype stores words in div.word elements with letter spans
        word_elements = driver.find_elements(By.CSS_SELECTOR, "div#words div.word")
        
        if not word_elements:
            print("No word elements found")
            return None
        
        # Extract text from each word
        text = ""
        for word_elem in word_elements:
            # Get the text content of the word by joining all letters
            letters = word_elem.find_elements(By.CSS_SELECTOR, "letter")
            word_text = "".join([letter.text for letter in letters])
            if word_text:
                text += word_text + " "
        
        result = text.strip()
        if result and len(result) > 10:
            return result
        
        return None
    except Exception as e:
        print(f"Error getting text: {e}")
        import traceback
        traceback.print_exc()
        return None

# ✅ Function: Type like a pro (fast & accurate)
def type_like_pro(text):
    """
    Types text like a professional typer:
    - Very fast typing speed
    - No mistakes
    - Occasional natural pauses
    - Human-like bursts of typing
    """
    try:
        # Try to find and focus the input field
        input_field = None
        
        # Try multiple selector options
        selectors = [
            "textarea#wordsInput",
            "input.inputhistory",
            "input[type='text']",
            "textarea"
        ]
        
        for selector in selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    input_field = elements[0]
                    print(f"✓ Found input field using: {selector}")
                    break
            except:
                continue
        
        if not input_field:
            print("⚠️ Could not find input field")
            return False
        
        # Focus the input field using JavaScript instead of clicking
        try:
            driver.execute_script("arguments[0].focus();", input_field)
            print("✓ Focused input field using JavaScript")
            time.sleep(0.5)
        except:
            print("⚠️ Could not focus with JavaScript")
            return False
        
        # Type character by character with professional speed
        print(f"⌨️ Typing {len(text)} characters...")
        chars_typed = 0
        
        for i, char in enumerate(text):
            try:
                # Professional typing: very consistent and fast speed
                # with occasional pauses to seem human
                random_val = random.random()
                
                if random_val < 0.02:  # 2% micro-pause
                    time.sleep(random.uniform(0.08, 0.15))
                elif random_val < 0.05:  # 3% word pause
                    time.sleep(random.uniform(0.15, 0.25))
                else:  # Fast consistent typing
                    time.sleep(random.uniform(0.02, 0.04))
                
                input_field.send_keys(char)
                chars_typed += 1
                
                # Progress indicator
                if (i + 1) % 100 == 0:
                    print(f"  💬 Typed {i + 1}/{len(text)} characters...")
            
            except Exception as e:
                print(f"\n⚠️ Error at char {i}: {str(e)[:80]}")
                print(f"   Typed {chars_typed} chars before error")
                time.sleep(1)
                try:
                    input_field.send_keys(char)
                    chars_typed += 1
                except:
                    print(f"   Failed to recover. Stopping.")
                    return False
        
        print(f"✅ Success! Typed {chars_typed}/{len(text)} characters")
        return True
        
    except Exception as e:
        print(f"❌ Error typing: {e}")
        import traceback
        traceback.print_exc()
        return False

# ✅ Main execution
print("⏳ Waiting for Monkeytype to load...")
time.sleep(8)  # Give more time for Monkeytype to fully load

print("📝 Extracting text to type...")
text_to_type = get_typing_text()

if text_to_type:
    print(f"\n✨ SUCCESS! Found text:")
    print(f"🎯 {text_to_type[:80]}...")
    print(f"📊 {len(text_to_type)} characters to type\n")
    print("⌨️ Starting to type like a pro in 2 seconds...")
    time.sleep(2)
    type_like_pro(text_to_type)
    
    # Wait to see results
    print("⏳ Waiting 10 seconds to see results...")
    time.sleep(10)
else:
    print("\n❌ Could not extract text from Monkeytype")
    print("The page may not have loaded properly.")

print("✨ Bot finished! Check the browser to see results.")