# sbooking_automation.py - COMPLETE FIXED VERSION
import os
import sys
import time
import re
import logging
import cv2
import numpy as np
import pyautogui
import pygetwindow as gw
import mss
from PIL import Image
import pytesseract
import json

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

try:
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    pytesseract.get_tesseract_version()
    logging.info("Tesseract OCR configured")
except:
    logging.warning("Tesseract not found")


class SVisionEngine:
    def __init__(self):
        self.sct = mss.mss()
        self.screen_width, self.screen_height = pyautogui.size()
        self.center_x = self.screen_width // 2
        self.center_y = self.screen_height // 2
        self.bookmyshow_region = None
        self.bookmyshow_window = None
        
        self.date_positions = {}
        self.available_dates = []
        self.unavailable_dates = []
        self.selected_date = None
        self.default_date = None
        self.movie_name = None
        
        self.magnifying_glass_position = None
        self.search_icon_offset = None
        
        self.cached_window = None
        self.cache_time = 0
        self.cache_duration = 0.3
        
        print(f"📺 Screen: {self.screen_width}x{self.screen_height}")
        print(f"🎯 Center: ({self.center_x}, {self.center_y})")
    
    def get_bookmyshow_window(self):
        try:
            if self.bookmyshow_region:
                return True
            
            window_titles = [
                'BookMyShow', 'bookmyshow', 'Book My Show', 'book my show',
                'Spider-Man', 'INOX', 'PVR', 'Cinepolis', 'Miraj'
            ]
            
            for title in window_titles:
                windows = gw.getWindowsWithTitle(title)
                if windows:
                    window = windows[0]
                    if window.isMinimized:
                        window.restore()
                    if not window.isActive:
                        try:
                            window.activate()
                        except:
                            pass
                    time.sleep(0.1)
                    
                    self.bookmyshow_window = window
                    left = max(0, window.left)
                    top = max(0, window.top)
                    self.bookmyshow_region = (left, top, window.width, window.height)
                    logging.info(f"📱 Found window at ({left}, {top})")
                    return True
            
            self.bookmyshow_region = (0, 0, self.screen_width, self.screen_height)
            return False
                
        except Exception as e:
            logging.error(f"Window detection error: {e}")
            self.bookmyshow_region = (0, 0, self.screen_width, self.screen_height)
            return False
    
    def capture_window_only(self):
        try:
            current_time = time.time()
            
            if self.cached_window is not None and (current_time - self.cache_time) < self.cache_duration:
                return self.cached_window, self.cached_offset_x, self.cached_offset_y
            
            if self.bookmyshow_region:
                left, top, width, height = self.bookmyshow_region
                monitor = {'left': left, 'top': top, 'width': width, 'height': height}
                screenshot = self.sct.grab(monitor)
                img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
                window_img = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
                
                self.cached_window = window_img
                self.cached_offset_x = left
                self.cached_offset_y = top
                self.cache_time = current_time
                
                return window_img, left, top
            else:
                monitor = {'left': 0, 'top': 0, 'width': self.screen_width, 'height': self.screen_height}
                screenshot = self.sct.grab(monitor)
                img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
                window_img = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
                
                self.cached_window = window_img
                self.cached_offset_x = 0
                self.cached_offset_y = 0
                self.cache_time = current_time
                
                return window_img, 0, 0
        except Exception as e:
            logging.error(f"Window capture error: {e}")
            return None, 0, 0
    
    def clear_cache(self):
        self.cached_window = None
        self.cache_time = 0
    
    def check_text_color(self, image, x, y, width, height):
        try:
            roi = image[
                max(0, y - 3):min(image.shape[0], y + height + 3),
                max(0, x - 3):min(image.shape[1], x + width + 3)
            ]
            
            if roi.size == 0:
                return 'grey'
            
            roi_gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
            
            flat = roi_gray.flatten()
            flat_sorted = np.sort(flat)
            darkest_percentile = int(len(flat_sorted) * 0.1)
            if darkest_percentile < 1:
                darkest_percentile = 1
            
            darkest_pixels = flat_sorted[:darkest_percentile]
            avg_darkest = np.mean(darkest_pixels)
            
            overall_avg = np.mean(flat)
            
            if avg_darkest < 80:
                return 'black'
            
            if avg_darkest > 150 and overall_avg > 200:
                return 'white'
            
            if 80 <= avg_darkest <= 150:
                return 'grey'
            
            if avg_darkest > 150 and overall_avg < 200:
                return 'grey'
            
            return 'grey'
            
        except Exception as e:
            logging.error(f"Text color check error: {e}")
            return 'grey'
    
    def is_red_background(self, search_area, num_data):
        """
        FIXED: Better red background detection for selected dates.
        The selected date has a RED background with WHITE text.
        """
        try:
            x = num_data['left']
            y = num_data['top']
            w = num_data['width']
            h = num_data['height']
            
            # Expand the ROI to catch the background around the number
            roi = search_area[
                max(0, y - 10):min(search_area.shape[0], y + h + 10),
                max(0, x - 15):min(search_area.shape[1], x + w + 15)
            ]
            
            if roi.size == 0:
                return False
            
            hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
            
            # Red color range (broader to catch more red shades)
            lower_red1 = np.array([0, 50, 50])
            upper_red1 = np.array([10, 255, 255])
            lower_red2 = np.array([160, 50, 50])
            upper_red2 = np.array([180, 255, 255])
            
            mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
            mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
            red_mask = mask1 + mask2
            
            red_pixel_count = np.sum(red_mask > 0)
            
            total_pixels = roi.shape[0] * roi.shape[1]
            red_ratio = red_pixel_count / total_pixels if total_pixels > 0 else 0
            
            logging.info(f"🔴 Red pixels: {red_pixel_count}, ratio: {red_ratio:.2f}, total: {total_pixels}")
            
            # LOWERED THRESHOLD to catch more red backgrounds
            if red_pixel_count > 50 or red_ratio > 0.08:
                logging.info(f"🔴 Date {num_data['num']} has red background (selected)")
                return True
            
            return False
            
        except Exception as e:
            logging.error(f"Red background check error: {e}")
            return False
    
    def find_available_dates(self):
        """
        FIXED: Dynamic date detection with better OCR and red background detection.
        """
        try:
            logging.info("🔍 Finding available dates...")
            
            self.get_bookmyshow_window()
            window_img, offset_x, offset_y = self.capture_window_only()
            if window_img is None:
                return []
            
            h, w = window_img.shape[:2]
            
            # Search the top portion of the window
            search_y_start = int(h * 0.02)
            search_y_end = int(h * 0.50)
            search_x_start = int(w * 0.02)
            search_x_end = int(w * 0.85)
            
            logging.info(f"📐 Search area: y={search_y_start}-{search_y_end}, x={search_x_start}-{search_x_end}")
            
            search_area = window_img[search_y_start:search_y_end, search_x_start:search_x_end]
            
            if search_area.size == 0:
                return []
            
            gray = cv2.cvtColor(search_area, cv2.COLOR_BGR2GRAY)
            
            # =============================================
            # OCR with multiple preprocessing techniques
            # =============================================
            all_numbers = []
            
            # Technique 1: Adaptive Threshold
            thresh1 = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
            
            # Technique 2: Otsu Threshold
            _, thresh2 = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Technique 3: CLAHE + Threshold
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            enhanced = clahe.apply(gray)
            _, thresh3 = cv2.threshold(enhanced, 150, 255, cv2.THRESH_BINARY)
            
            # Use all three techniques and combine results
            for thresh in [thresh1, thresh2, thresh3]:
                data = pytesseract.image_to_data(thresh, output_type=pytesseract.Output.DICT)
                
                for i in range(len(data['text'])):
                    text = data['text'][i].strip()
                    if text.isdigit():
                        num = int(text)
                        if 1 <= num <= 31:
                            x = search_x_start + data['left'][i] + data['width'][i] // 2
                            y = search_y_start + data['top'][i] + data['height'][i] // 2
                            # Check if this number is already in our list (avoid duplicates)
                            is_duplicate = False
                            for existing in all_numbers:
                                if existing['num'] == num and abs(existing['x'] - x) < 30 and abs(existing['y'] - y) < 30:
                                    is_duplicate = True
                                    break
                            if not is_duplicate:
                                all_numbers.append({
                                    'num': num,
                                    'x': x,
                                    'y': y,
                                    'left': data['left'][i],
                                    'top': data['top'][i],
                                    'width': data['width'][i],
                                    'height': data['height'][i],
                                    'confidence': data['conf'][i] if 'conf' in data else 0
                                })
                                logging.info(f"🔍 Found number {num} at ({x}, {y})")
            
            if not all_numbers:
                logging.warning("⚠️ No numbers found")
                return []
            
            # =============================================
            # GROUP BY Y POSITION
            # =============================================
            y_groups = {}
            for num_data in all_numbers:
                y_key = round(num_data['y'] / 15) * 15
                if y_key not in y_groups:
                    y_groups[y_key] = []
                y_groups[y_key].append(num_data)
            
            # =============================================
            # SCORE EACH GROUP TO FIND THE DATE ROW
            # =============================================
            best_group = None
            best_score = -1
            
            for y_key, group in y_groups.items():
                if len(group) < 3:
                    continue
                
                group.sort(key=lambda d: d['x'])
                
                # Count consecutive numbers (with wrap-around)
                nums = [d['num'] for d in group]
                consecutive_count = 0
                
                for i in range(len(nums) - 1):
                    if nums[i+1] == nums[i] + 1 or (nums[i] == 31 and nums[i+1] == 1):
                        consecutive_count += 1
                
                # Score: more numbers + more consecutive = better
                score = len(group) + consecutive_count * 3
                
                logging.info(f"📊 Y={y_key}: {len(group)} numbers, {consecutive_count} consecutive, score={score}")
                
                if score > best_score:
                    best_score = score
                    best_group = group
            
            if not best_group:
                logging.warning("⚠️ No date row found")
                return []
            
            logging.info(f"✅ Found date row with {len(best_group)} numbers")
            
            # =============================================
            # FILTER OUT OUTLIERS BY SPACING
            # =============================================
            best_group.sort(key=lambda d: d['x'])
            
            if len(best_group) >= 3:
                spacings = []
                for i in range(1, len(best_group)):
                    spacing = best_group[i]['x'] - best_group[i-1]['x']
                    if 30 < spacing < 150:
                        spacings.append(spacing)
                
                if spacings:
                    avg_spacing = sum(spacings) / len(spacings)
                    logging.info(f"📊 Average spacing: {avg_spacing:.1f}px")
                    
                    filtered_group = [best_group[0]]
                    for i in range(1, len(best_group)):
                        spacing = best_group[i]['x'] - best_group[i-1]['x']
                        if spacing > avg_spacing * 0.5 and spacing < avg_spacing * 1.5:
                            filtered_group.append(best_group[i])
                        else:
                            logging.info(f"⚠️ Skipping number {best_group[i]['num']} - spacing {spacing}px")
                    
                    if len(filtered_group) >= 3:
                        best_group = filtered_group
            
            # =============================================
            # PROCESS THE DATES
            # =============================================
            date_positions = {}
            available_dates = []
            unavailable_dates = []
            default_date = None
            
            for num_data in best_group:
                num = num_data['num']
                screen_x = offset_x + num_data['x']
                screen_y = offset_y + num_data['y']
                
                # Check text color
                color = self.check_text_color(
                    search_area,
                    num_data['left'],
                    num_data['top'],
                    num_data['width'],
                    num_data['height']
                )
                
                # Check for red background (selected date)
                is_red = self.is_red_background(search_area, num_data)
                
                if is_red:
                    default_date = num
                    available_dates.append(num)
                    date_positions[num] = (screen_x, screen_y)
                    logging.info(f"🔴 Date {num} is SELECTED/DEFAULT (red background)")
                elif color == 'black':
                    available_dates.append(num)
                    date_positions[num] = (screen_x, screen_y)
                    logging.info(f"📅 Date {num} is AVAILABLE (black text)")
                else:
                    unavailable_dates.append(num)
                    logging.info(f"📅 Date {num} is UNAVAILABLE (grey text)")
            
            self.available_dates = sorted(available_dates)
            self.unavailable_dates = sorted(unavailable_dates)
            self.date_positions = date_positions
            self.default_date = default_date
            
            logging.info(f"✅ Available dates: {self.available_dates}")
            if default_date:
                logging.info(f"🔴 Default/Selected date: {default_date}")
            
            return self.available_dates
            
        except Exception as e:
            logging.error(f"Date detection error: {e}")
            return []
    
    # ========================================
    # SCROLLING METHODS
    # ========================================
    
    def scroll_down(self, amount=100):
        try:
            self.get_bookmyshow_window()
            pyautogui.click(self.center_x, self.center_y)
            time.sleep(0.2)
            pyautogui.scroll(-amount)
            time.sleep(0.3)
            return True
        except Exception as e:
            logging.error(f"Scroll down error: {e}")
            return False
    
    def scroll_up(self, amount=100):
        try:
            self.get_bookmyshow_window()
            pyautogui.click(self.center_x, self.center_y)
            time.sleep(0.2)
            pyautogui.scroll(amount)
            time.sleep(0.3)
            return True
        except Exception as e:
            logging.error(f"Scroll up error: {e}")
            return False
    
    def drag_scroll_down(self, distance=300):
        try:
            self.get_bookmyshow_window()
            x, y = self.center_x, self.center_y
            pyautogui.moveTo(x, y, duration=0.1)
            pyautogui.mouseDown()
            pyautogui.moveTo(x, y + distance, duration=0.5)
            pyautogui.mouseUp()
            time.sleep(0.3)
            return True
        except Exception as e:
            logging.error(f"Drag scroll down error: {e}")
            return False
    
    def drag_scroll_up(self, distance=300):
        try:
            self.get_bookmyshow_window()
            x, y = self.center_x, self.center_y
            pyautogui.moveTo(x, y, duration=0.1)
            pyautogui.mouseDown()
            pyautogui.moveTo(x, y - distance, duration=0.5)
            pyautogui.mouseUp()
            time.sleep(0.3)
            return True
        except Exception as e:
            logging.error(f"Drag scroll up error: {e}")
            return False
    
    def smooth_scroll_down(self, total_distance=500, steps=5):
        try:
            step = total_distance // steps
            for i in range(steps):
                self.scroll_down(step)
                time.sleep(0.1)
            return True
        except Exception as e:
            logging.error(f"Smooth scroll down error: {e}")
            return False
    
    def smooth_scroll_up(self, total_distance=500, steps=5):
        try:
            step = total_distance // steps
            for i in range(steps):
                self.scroll_up(step)
                time.sleep(0.1)
            return True
        except Exception as e:
            logging.error(f"Smooth scroll up error: {e}")
            return False
    
    # ========================================
    # THEATER SEARCH
    # ========================================
    
    def find_magnifying_glass(self, window_img, offset_x=0, offset_y=0):
        try:
            logging.info("🔍 Looking for magnifying glass icon...")
            
            h, w = window_img.shape[:2]
            
            search_y_start = int(h * 0.10)
            search_y_end = int(h * 0.45)
            search_x_start = int(w * 0.50)
            search_x_end = int(w * 0.98)
            
            search_area = window_img[search_y_start:search_y_end, search_x_start:search_x_end]
            
            if search_area.size == 0:
                return None
            
            try:
                gray_search = cv2.cvtColor(search_area, cv2.COLOR_BGR2GRAY)
                thresh_search = cv2.adaptiveThreshold(gray_search, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
                
                text_data = pytesseract.image_to_data(thresh_search, output_type=pytesseract.Output.DICT)
                
                for i in range(len(text_data['text'])):
                    word = text_data['text'][i].strip().lower()
                    
                    if 'sort' in word:
                        sort_x = text_data['left'][i]
                        sort_y = text_data['top'][i]
                        sort_w = text_data['width'][i]
                        sort_h = text_data['height'][i]
                        
                        click_x = offset_x + search_x_start + sort_x + sort_w + 75
                        click_y = offset_y + search_y_start + sort_y + (sort_h // 2)
                        
                        self.magnifying_glass_position = (click_x, click_y)
                        return (click_x, click_y)
            except Exception as e:
                logging.warning(f"Sort By detection failed: {e}")
            
            fallback_x = offset_x + int(w * 0.88)
            fallback_y = offset_y + int(h * 0.10)
            
            self.magnifying_glass_position = (fallback_x, fallback_y)
            return (fallback_x, fallback_y)
            
        except Exception as e:
            logging.error(f"Magnifying glass detection error: {e}")
            return None
    
    def click_magnifying_glass(self):
        try:
            if self.magnifying_glass_position is None:
                window_img, offset_x, offset_y = self.capture_window_only()
                if window_img is not None:
                    self.find_magnifying_glass(window_img, offset_x, offset_y)
            
            if self.magnifying_glass_position:
                x, y = self.magnifying_glass_position
                logging.info(f"🔍 Clicking search icon at ({x}, {y})")
                pyautogui.moveTo(x, y, duration=0.3)
                time.sleep(0.3)
                pyautogui.click()
                time.sleep(0.8)
                return True
            
            return False
        except Exception as e:
            logging.error(f"Magnifying glass click error: {e}")
            return False
    
    def type_theater_name(self, theater_name):
        try:
            logging.info(f"📝 Typing theater name: {theater_name}")
            
            time.sleep(0.5)
            
            time.sleep(0.2)
            
            pyautogui.hotkey('ctrl', 'a')
            time.sleep(0.1)
            pyautogui.press('backspace')
            time.sleep(0.2)
            
            pyautogui.write(theater_name)
            time.sleep(0.5)
            
            pyautogui.press('enter')
            time.sleep(1.5)
            
            return True
        except Exception as e:
            logging.error(f"Type theater name error: {e}")
            return False
    
    def search_theater(self, theater_name):
        try:
            logging.info(f"🔍 Searching for theater: {theater_name}")
            
            if not self.click_magnifying_glass():
                logging.warning("⚠️ Could not click magnifying glass")
                return False
            
            if not self.type_theater_name(theater_name):
                logging.warning("⚠️ Could not type theater name")
                return False
            
            pyautogui.moveTo(self.center_x, self.center_y, duration=0.3)
            logging.info("🎯 Cursor moved to center for manual interaction")
            
            return True
            
        except Exception as e:
            logging.error(f"Theater search error: {e}")
            return False
    
    def select_date(self, date_number):
        try:
            logging.info(f"📅 Selecting date: {date_number}")
            
            if not self.date_positions:
                self.find_available_dates()
            
            if date_number not in self.available_dates:
                logging.warning(f"⚠️ Date {date_number} is not available")
                return False
            
            if date_number in self.date_positions:
                x, y = self.date_positions[date_number]
                logging.info(f"🎯 Clicking date {date_number} at ({x}, {y})")
                pyautogui.moveTo(x, y, duration=0.1)
                time.sleep(0.05)
                pyautogui.click()
                logging.info(f"✅ Clicked date {date_number}")
                self.selected_date = date_number
                
                self.clear_cache()
                time.sleep(0.5)
                return True
            else:
                logging.error(f"❌ Position for date {date_number} not found")
                return False
                
        except Exception as e:
            logging.error(f"Date selection error: {e}")
            return False
    
    def get_available_dates(self):
        if not self.available_dates:
            self.find_available_dates()
        return self.available_dates
    
    def get_default_date(self):
        if self.default_date is None:
            self.find_available_dates()
        return self.default_date
    
    def get_movie_name(self):
        try:
            self.get_bookmyshow_window()
            window_img, offset_x, offset_y = self.capture_window_only()
            if window_img is None:
                return "Movie"
            
            h, w = window_img.shape[:2]
            
            title_y_start = int(h * 0.02)
            title_y_end = int(h * 0.12)
            title_x_start = int(w * 0.05)
            title_x_end = int(w * 0.70)
            
            title_area = window_img[title_y_start:title_y_end, title_x_start:title_x_end]
            
            if title_area.size == 0:
                return "Movie"
            
            gray = cv2.cvtColor(title_area, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
            
            title_text = pytesseract.image_to_string(thresh).strip()
            
            if title_text:
                lines = [l.strip() for l in title_text.split('\n') if l.strip()]
                for line in lines:
                    if 'http' in line or '.com' in line or '.in' in line:
                        continue
                    if len(line) > 100:
                        continue
                    if len(line) > 5 and len(line) < 80:
                        clean_title = re.sub(r'[^a-zA-Z0-9\s\-:()]', '', line)
                        if clean_title:
                            self.movie_name = clean_title
                            logging.info(f"🎬 Movie: {self.movie_name}")
                            return self.movie_name
            
            return "Movie"
            
        except Exception as e:
            logging.error(f"Movie detection error: {e}")
            return "Movie"
    
    def speak_available_dates(self):
        dates = self.get_available_dates()
        if not dates:
            return "No available dates found"
        
        date_str = ", ".join([str(d) for d in dates])
        
        default = self.get_default_date()
        if default:
            return f"Available dates: {date_str}. Currently selected date is {default}."
        return f"Available dates: {date_str}."


class SBookingAutomation:
    def __init__(self):
        self.vision = SVisionEngine()
        self.available_dates = []
        self.selected_date = None
        self.movie_name = None
        self.keep_current_date = False
        logging.info("Movie Booking Automation initialized")
    
    def is_movie_selection_screen(self):
        try:
            self.vision.get_bookmyshow_window()
            window_img, _, _ = self.vision.capture_window_only()
            if window_img is None:
                return False
            
            dates = self.vision.find_available_dates()
            
            if dates:
                logging.info("✅ Movie selection screen confirmed!")
                return True
            
            return False
        except Exception as e:
            logging.error(f"Movie screen detection error: {e}")
            return False
    
    def get_available_dates(self):
        self.available_dates = self.vision.find_available_dates()
        return self.available_dates
    
    def get_default_date(self):
        return self.vision.get_default_date()
    
    def get_movie_name(self):
        self.movie_name = self.vision.get_movie_name()
        return self.movie_name
    
    def select_date(self, date_number):
        if self.keep_current_date:
            logging.info(f"📅 Keeping current date: {date_number} (no click needed)")
            self.selected_date = date_number
            return True
        
        result = self.vision.select_date(date_number)
        if result:
            self.selected_date = date_number
        return result
    
    def search_theater(self, theater_name):
        return self.vision.search_theater(theater_name)
    
    def scroll_down(self):
        return self.vision.scroll_down()
    
    def scroll_up(self):
        return self.vision.scroll_up()
    
    def drag_scroll_down(self):
        return self.vision.drag_scroll_down()
    
    def drag_scroll_up(self):
        return self.vision.drag_scroll_up()
    
    def smooth_scroll_down(self):
        return self.vision.smooth_scroll_down()
    
    def smooth_scroll_up(self):
        return self.vision.smooth_scroll_up()
    
    def get_theater_from_command(self, command):
        if not command:
            return None
        
        command = command.lower()
        prefixes = ['theater', 'theatre', 'cinema', 'show me', 'find', 'search']
        for prefix in prefixes:
            if command.startswith(prefix):
                command = command.replace(prefix, '', 1).strip()
        
        command = re.sub(r'[^a-zA-Z0-9\s]', '', command)
        return command.strip()
    
    def get_date_from_command(self, command):
        if not command:
            return None
        
        if command and ('current' in command.lower() or 'keep' in command.lower() or 'same' in command.lower()):
            self.keep_current_date = True
            default = self.get_default_date()
            if default:
                logging.info(f"📅 User wants to keep current date: {default} (no click needed)")
                return default
            else:
                available = self.get_available_dates()
                if available:
                    logging.info(f"📅 No default date found, using first available: {available[0]}")
                    return available[0]
                return None
        
        self.keep_current_date = False
        
        numbers = re.findall(r'\b([1-9]|1[0-9]|2[0-9]|3[0-1])\b', command)
        if numbers:
            num = int(numbers[0])
            if 1 <= num <= 31:
                return num
        
        number_words = {
            'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
            'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
            'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14,
            'fifteen': 15, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18,
            'nineteen': 19, 'twenty': 20, 'twenty one': 21, 'twenty two': 22,
            'twenty three': 23, 'twenty four': 24, 'twenty five': 25,
            'twenty six': 26, 'twenty seven': 27, 'twenty eight': 28,
            'twenty nine': 29, 'thirty': 30, 'thirty one': 31
        }
        
        for word, num in number_words.items():
            if word in command.lower():
                return num
        
        return None
    
    def speak_available_dates(self):
        return self.vision.speak_available_dates()
    
    def reset_state(self):
        self.available_dates = []
        self.selected_date = None
        self.movie_name = None
        self.keep_current_date = False
        self.vision.date_positions = {}
        self.vision.available_dates = []
        self.vision.unavailable_dates = []
        self.vision.selected_date = None
        self.vision.default_date = None
        self.vision.movie_name = None
        self.vision.magnifying_glass_position = None
        self.vision.clear_cache()


if __name__ == "__main__":
    automation = SBookingAutomation()
    print("✅ Movie Booking Automation ready!")