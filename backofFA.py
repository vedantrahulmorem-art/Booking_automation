import os
import subprocess
import time
import re
import pyautogui
import pygetwindow as gw
import pyperclip
import pytesseract
from PIL import ImageGrab, ImageOps, Image
import cv2
import numpy as np

# Set Tesseract path
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

class BookingAutomation:
    def __init__(self):
        self.user_phone = None
        self.user_email = None

    # ==============================================================
    # 1. CORE AUTOMATION FUNCTIONS
    # ==============================================================

    def open_webcatalog_and_click_bookmyshow(self, voice_engine):
        try:
            voice_engine.speak("Opening WebCatalog...")
            webcatalog_path = os.path.expanduser("~\\AppData\\Local\\Programs\\WebCatalog\\WebCatalog.exe")
            if os.path.exists(webcatalog_path):
                subprocess.Popen([webcatalog_path])
                time.sleep(8)
            else:
                voice_engine.speak("Please open WebCatalog manually.")
                return False
            
            voice_engine.speak("Clicking on BookMyShow icon...")
            screen_width, screen_height = pyautogui.size()
            x = screen_width // 2 - 100
            y = screen_height // 2 - 50
            pyautogui.click(x, y)
            time.sleep(5)
            return True
        except Exception as e:
            print(f"❌ WebCatalog open error: {e}")
            return False

    def ultra_fast_paste_and_search(self, movie_name, voice_engine):
        try:
            voice_engine.speak(f"Searching for {movie_name}...")
            movie_name_clean = re.sub(r'\b(book|ticket|tickets|for|please|1|2|3|4|5|bangalore|mumbai|delhi|pune|chennai|hyderabad)\b', '', movie_name.lower()).strip()
            pyperclip.copy(movie_name_clean)
            time.sleep(0.2)
            
            windows = gw.getWindowsWithTitle('BookMyShow')
            if windows: windows[0].activate()
            time.sleep(1)

            screen_width, screen_height = pyautogui.size()
            search_x = screen_width // 2
            search_y = 150
            pyautogui.click(search_x, search_y)

            voice_engine.speak("Waiting for search bar to render...")
            search_ready = False
            for attempt in range(10):
                try:
                    screenshot = ImageGrab.grab()
                    inverted = ImageOps.invert(screenshot.convert('L'))
                    data = pytesseract.image_to_data(inverted, output_type=pytesseract.Output.DICT)
                    if len(data['text']) > 0:
                        search_ready = True
                        break
                except:
                    pass
                time.sleep(0.5)
            
            if not search_ready:
                voice_engine.speak("Search bar took too long. Trying fallback paste...")
            
            pyautogui.hotkey('ctrl', 'v')
            time.sleep(0.1)
            pyautogui.press('enter')
            time.sleep(5)
            voice_engine.speak(f"Searched for {movie_name_clean} successfully!")
            return True
        except Exception as e:
            print(f"❌ Search error: {e}")
            return False

    def click_first_movie_result(self, voice_engine):
        try:
            voice_engine.speak("Opening first movie result...")
            screen_width, screen_height = pyautogui.size()
            pyautogui.click(screen_width // 2, 430)
            time.sleep(4)
            return True
        except Exception as e:
            print(f"❌ Movie click error: {e}")
            return False

    def get_bookmyshow_window_region(self):
        windows = gw.getWindowsWithTitle('BookMyShow')
        if not windows:
            windows = gw.getWindowsWithTitle('bookmyshow')
        if windows:
            window = windows[0]
            return (window.left, window.top, window.width, window.height)
        return None

    def click_book_tickets_button_dynamic(self, voice_engine):
        try:
            voice_engine.speak("Clicking Book tickets button...")
            region = self.get_bookmyshow_window_region()
            if not region:
                screen_width, screen_height = pyautogui.size()
                pyautogui.click(screen_width // 2 - 80, 650)
                time.sleep(3)
                return True
            
            left, top, width, height = region
            center_x = left + (width // 2)
            dynamic_x = int(center_x - (width * 0.08))
            pyautogui.click(dynamic_x, 650)
            time.sleep(3)
            return True
        except Exception as e:
            print(f"❌ Dynamic button click error: {e}")
            return False

    # ==============================================================
    # 2. POPUP DETECTION AND DECISION MAKING
    # ==============================================================

    def detect_dark_overlay_and_popup(self, voice_engine):
        try:
            voice_engine.speak("Scanning for popups...")
            
            screenshot = ImageGrab.grab()
            cv_img = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
            
            gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
            avg_brightness = np.mean(gray)
            
            if avg_brightness > 100:
                voice_engine.speak("Screen is bright. No popup detected.")
                return True
            
            voice_engine.speak(f"Screen dimmed (Brightness: {avg_brightness:.1f}). Finding popup box...")
            
            _, thresh = cv2.threshold(gray, 220, 255, cv2.THRESH_BINARY)
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            screen_width, screen_height = pyautogui.size()
            center_x = screen_width // 2
            center_y = screen_height // 2
            
            popup_box = None
            for contour in contours:
                x, y, w, h = cv2.boundingRect(contour)
                if w > 300 and h > 200 and w < 800 and h < 800:
                    box_center_x = x + (w // 2)
                    box_center_y = y + (h // 2)
                    if abs(box_center_x - center_x) < 300 and abs(box_center_y - center_y) < 300:
                        popup_box = (x, y, x + w, y + h)
                        break
            
            if not popup_box:
                voice_engine.speak("Screen dimmed but no white box found. Continuing...")
                return True
            
            x1, y1, x2, y2 = popup_box
            popup_image = ImageGrab.grab(bbox=(x1, y1, x2, y2))
            data = pytesseract.image_to_data(popup_image, output_type=pytesseract.Output.DICT)
            
            popup_text = ""
            for i, word in enumerate(data['text']):
                popup_text += word.strip() + " "
            
            if "rated" in popup_text.lower() or "18+" in popup_text:
                voice_engine.speak("Detected: Age Verification Popup (18+).")
                return self._click_red_button_at_bottom(x1, y1, x2, y2, voice_engine)

            elif "language" in popup_text.lower() and "format" in popup_text.lower():
                voice_engine.speak("Detected: Language & Format Selection Popup.")
                return self._handle_language_format_popup(x1, y1, x2, y2, voice_engine)

            elif "terms" in popup_text.lower() and "conditions" in popup_text.lower():
                voice_engine.speak("Detected: Terms & Conditions Popup.")
                return self._click_red_button_at_bottom(x1, y1, x2, y2, voice_engine)

            elif "seats" in popup_text.lower() or "seat" in popup_text.lower():
                voice_engine.speak("Detected: Seat Selection Popup.")
                return True

            else:
                voice_engine.speak(f"Detected: Unknown Popup. Please handle manually.")
                return True
                
        except Exception as e:
            print(f"❌ Popup detection error: {e}")
            return True

    # ==============================================================
    # 3. SEE & KNOW LOGIC
    # ==============================================================

    def _click_red_button_at_bottom(self, x1, y1, x2, y2, voice_engine):
        try:
            button_region = (x1, y2 - 100, x2, y2)
            button_image = ImageGrab.grab(bbox=button_region)
            
            cv_btn = cv2.cvtColor(np.array(button_image), cv2.COLOR_RGB2BGR)
            hsv = cv2.cvtColor(cv_btn, cv2.COLOR_BGR2HSV)
            
            lower_red1 = np.array([0, 70, 50])
            upper_red1 = np.array([10, 255, 255])
            lower_red2 = np.array([170, 70, 50])
            upper_red2 = np.array([180, 255, 255])
            
            mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
            mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
            red_mask = mask1 + mask2
            
            contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if contours:
                largest_contour = max(contours, key=cv2.contourArea)
                bx, by, bw, bh = cv2.boundingRect(largest_contour)
                
                if bw > 100 and bh > 30:
                    button_x = button_region[0] + bx + (bw // 2)
                    button_y = button_region[1] + by + (bh // 2)
                    pyautogui.click(button_x, button_y)
                    time.sleep(2)
                    return True
            return True
        except Exception as e:
            print(f"❌ Red button error: {e}")
            return True

    def _handle_language_format_popup(self, x1, y1, x2, y2, voice_engine):
        """
        FIXED: Language & Format Popup handler with proper clicking
        """
        while True:
            try:
                # Take screenshot of the popup
                popup_image = ImageGrab.grab(bbox=(x1, y1, x2, y2))
                data = pytesseract.image_to_data(popup_image, output_type=pytesseract.Output.DICT)
                
                # Collect ALL text elements with positions
                all_elements = []
                for i, word in enumerate(data['text']):
                    word_clean = word.strip()
                    if word_clean and len(word_clean) > 0:
                        word_clean = re.sub(r'[^a-zA-Z0-9\s]', '', word_clean)
                        if word_clean:
                            all_elements.append({
                                'text': word_clean,
                                'x': x1 + data['left'][i],
                                'y': y1 + data['top'][i],
                                'w': data['width'][i],
                                'h': data['height'][i],
                                'top': y1 + data['top'][i],
                                'bottom': y1 + data['top'][i] + data['height'][i],
                                'left': x1 + data['left'][i],
                                'right': x1 + data['left'][i] + data['width'][i]
                            })
                
                # Identify languages
                languages = ['ENGLISH', 'HINDI', 'TAMIL', 'TELUGU', 'MALAYALAM', 'KANNADA']
                language_elements = []
                for elem in all_elements:
                    if elem['text'].upper() in languages:
                        language_elements.append(elem)
                
                # Identify formats
                format_keywords = ['2D', '3D', '4DX', 'DOLBY', 'EPIQ', 'ICE', 'IMAX']
                format_elements = []
                
                for elem in all_elements:
                    text_upper = elem['text'].upper()
                    for keyword in format_keywords:
                        if keyword in text_upper:
                            format_elements.append(elem)
                            break
                
                # Build language-format map
                language_format_map = {}
                for lang in language_elements:
                    lang_name = lang['text']
                    lang_y = lang['bottom']
                    lang_x = lang['x']
                    
                    lang_formats = []
                    for fmt in format_elements:
                        fmt_y = fmt['top']
                        fmt_x = fmt['x']
                        
                        if fmt_y > lang_y:
                            if abs(fmt_x - lang_x) < 300:
                                lang_formats.append(fmt)
                            elif fmt_y - lang_y < 150:
                                lang_formats.append(fmt)
                    
                    unique_formats = []
                    seen_texts = set()
                    for fmt in lang_formats:
                        if fmt['text'] not in seen_texts:
                            unique_formats.append(fmt)
                            seen_texts.add(fmt['text'])
                    
                    language_format_map[lang_name] = unique_formats
                
                # Show options
                voice_engine.speak("Options:")
                for lang, fmts in language_format_map.items():
                    if fmts:
                        fmt_names = [f['text'] for f in fmts]
                        voice_engine.speak(f"{lang}: {', '.join(fmt_names)}")
                
                voice_engine.speak("Say language and format (e.g., 'English 3D')")
                user_input = voice_engine.listen()
                
                if user_input.lower() in ['skip', 'skip this', 'next', 'cancel']:
                    voice_engine.speak("Skipping.")
                    return True
                
                user_upper = user_input.upper()
                
                # Find language
                selected_lang = None
                for lang in language_format_map.keys():
                    if lang in user_upper:
                        selected_lang = lang
                        break
                
                if not selected_lang:
                    if language_format_map:
                        selected_lang = list(language_format_map.keys())[0]
                    else:
                        return True
                
                # =============================================
                # FIXED FORMAT SELECTION - EXACT MATCH ONLY
                # =============================================
                selected_format = None
                
                # Check what format the user wants
                format_keywords = ['2D', '3D', '4DX', 'ICE', 'DOLBY', 'EPIQ', 'IMAX']
                user_wanted_format = None
                for keyword in format_keywords:
                    if keyword in user_upper:
                        user_wanted_format = keyword
                        break
                
                if user_wanted_format:
                    # Get available formats for the selected language
                    available_formats = language_format_map.get(selected_lang, [])
                    
                    # STEP 1: Look for EXACT match (e.g., "3D" matches exactly "3D", not "4DX3D")
                    for fmt in available_formats:
                        if fmt['text'].upper() == user_wanted_format:
                            selected_format = fmt
                            voice_engine.speak(f"Found exact match: {fmt['text']}")
                            break
                    
                    # STEP 2: If exact match not found, look for format that STARTS with the keyword
                    # (e.g., "3D" matches "3D" but NOT "4DX3D")
                    if not selected_format:
                        for fmt in available_formats:
                            fmt_upper = fmt['text'].upper()
                            # Check if the format text starts with the user's format
                            # or if the user's format is a standalone part
                            if fmt_upper == user_wanted_format:
                                selected_format = fmt
                                voice_engine.speak(f"Found match: {fmt['text']}")
                                break
                            # Check if it's a standalone format (not part of another format)
                            if user_wanted_format in fmt_upper:
                                # Make sure we don't match "3D" in "4DX3D"
                                if user_wanted_format == '3D' and '4DX' in fmt_upper:
                                    continue
                                if user_wanted_format == '2D' and '4DX' in fmt_upper:
                                    continue
                                selected_format = fmt
                                voice_engine.speak(f"Found match: {fmt['text']}")
                                break
                
                # If user didn't specify a format or no match found, use the first available
                if not selected_format and language_format_map.get(selected_lang):
                    available_formats = language_format_map.get(selected_lang, [])
                    # Prefer 2D or 3D over 4DX
                    preferred = ['2D', '3D']
                    for pref in preferred:
                        for fmt in available_formats:
                            if fmt['text'].upper() == pref:
                                selected_format = fmt
                                voice_engine.speak(f"Using preferred format: {fmt['text']}")
                                break
                        if selected_format:
                            break
                    
                    if not selected_format:
                        selected_format = available_formats[0]
                        voice_engine.speak(f"Using first available: {selected_format['text']}")
                
                # CLICK the selected format
                if selected_format:
                    click_x = selected_format['x'] + (selected_format['w'] // 2)
                    click_y = selected_format['y'] + (selected_format['h'] // 2)
                    
                    voice_engine.speak(f"Clicking {selected_format['text']} at ({click_x}, {click_y})")
                    pyautogui.moveTo(click_x, click_y, duration=0.3)
                    time.sleep(0.2)
                    pyautogui.click()
                    time.sleep(1)
                    
                    voice_engine.speak(f"Selected {selected_format['text']}")
                    return True
                else:
                    voice_engine.speak("No format found. Try again.")
                    continue
                    
            except Exception as e:
                print(f"❌ Language Format Popup Error: {e}")
                voice_engine.speak("Error. Try again.")
                continue

    # ==============================================================
    # 4. MAIN FLOW
    # ==============================================================

    def book_tickets_complete_flow(self, movie_name, voice_engine):
        try:
            if not self.open_webcatalog_and_click_bookmyshow(voice_engine):
                voice_engine.speak("Failed to open WebCatalog")
                return False
            
            if not self.ultra_fast_paste_and_search(movie_name, voice_engine):
                voice_engine.speak("Failed to search movie")
                return False
            
            if not self.click_first_movie_result(voice_engine):
                voice_engine.speak("Failed to open movie")
                return False

            if not self.click_book_tickets_button_dynamic(voice_engine):
                voice_engine.speak("Failed to click Book Tickets")
                return False

            self.detect_dark_overlay_and_popup(voice_engine)
            
            voice_engine.speak("Popup handling completed!")
            return True

        except Exception as e:
            print(f"❌ Full Flow Error: {e}")
            voice_engine.speak(f"Error: {str(e)}")
            return False