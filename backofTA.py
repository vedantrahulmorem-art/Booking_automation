# backofTA.py - COMPLETE FIXED VERSION with Contact Details & Submit fixes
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
from PIL import Image, ImageDraw, ImageFont
import pytesseract

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

try:
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    pytesseract.get_tesseract_version()
    logging.info("Tesseract OCR configured")
except:
    logging.warning("Tesseract not found")


class VisionEngine:
    def __init__(self):
        self.sct = mss.mss()
        self.screen_width, self.screen_height = pyautogui.size()
        self.center_x = self.screen_width // 2
        self.center_y = self.screen_height // 2
        
        self.seat_positions = {}
        self.popup_region = None
        self.popup_detected = False
        self.button_position = None
        self.seat_templates = {}
        self.template_loaded = False
        
        self.pay_button_template = None
        self.accept_button_template = None
        self.skip_button_template = None
        self.submit_button_template = None
        self.select_seats_template = None
        
        self.bookmyshow_window = None
        self.bookmyshow_region = None
        
        self.booking_completed = False
        self.currently_selected_seat = None
        self.pay_clicked = False
        
        print(f"📺 Screen: {self.screen_width}x{self.screen_height}")
        print(f"🎯 Center: ({self.center_x}, {self.center_y})")
        
        self.create_seat_templates()
        self.create_pay_button_template()
        self.create_accept_button_template()
        self.create_skip_button_template()
        self.create_submit_button_template()
        self.create_select_seats_template()
    
    def create_seat_templates(self):
        """Create templates for seat numbers 1-10"""
        try:
            print("🔧 Creating seat number templates...")
            for num in range(1, 11):
                img = Image.new('L', (30, 40), color=255)
                draw = ImageDraw.Draw(img)
                try:
                    font = ImageFont.truetype("arial.ttf", 24)
                except:
                    font = ImageFont.load_default()
                draw.text((5, 5), str(num), fill=0, font=font)
                template = np.array(img)
                self.seat_templates[num] = template
                logging.info(f"✅ Created template for seat {num}")
            self.template_loaded = True
            logging.info("✅ All seat templates created successfully!")
        except Exception as e:
            logging.error(f"Template creation error: {e}")
            self.template_loaded = False
    
    def create_pay_button_template(self):
        """Create a template for the Pay button"""
        try:
            print("🔧 Creating Pay button template...")
            img = Image.new('RGB', (120, 40), color=(255, 255, 255))
            draw = ImageDraw.Draw(img)
            draw.rectangle([0, 0, 119, 39], fill=(220, 50, 50), outline=(200, 40, 40))
            
            try:
                font = ImageFont.truetype("arialbd.ttf", 18)
            except:
                try:
                    font = ImageFont.truetype("arial.ttf", 18)
                except:
                    font = ImageFont.load_default()
            
            draw.text((10, 10), "Pay", fill=(255, 255, 255), font=font)
            
            template = np.array(img)
            template_gray = cv2.cvtColor(template, cv2.COLOR_RGB2GRAY)
            self.pay_button_template = template_gray
            logging.info("✅ Pay button template created!")
        except Exception as e:
            logging.error(f"Pay button template creation error: {e}")
            self.pay_button_template = None
    
    def create_accept_button_template(self):
        """Create a template for the Accept button"""
        try:
            print("🔧 Creating Accept button template...")
            img = Image.new('RGB', (100, 40), color=(255, 255, 255))
            draw = ImageDraw.Draw(img)
            draw.rectangle([0, 0, 99, 39], fill=(220, 50, 50), outline=(200, 40, 40))
            
            try:
                font = ImageFont.truetype("arialbd.ttf", 18)
            except:
                try:
                    font = ImageFont.truetype("arial.ttf", 18)
                except:
                    font = ImageFont.load_default()
            
            draw.text((20, 10), "Accept", fill=(255, 255, 255), font=font)
            
            template = np.array(img)
            template_gray = cv2.cvtColor(template, cv2.COLOR_RGB2GRAY)
            self.accept_button_template = template_gray
            logging.info("✅ Accept button template created!")
        except Exception as e:
            logging.error(f"Accept button template creation error: {e}")
            self.accept_button_template = None
    
    def create_skip_button_template(self):
        """Create a template for the Skip button"""
        try:
            print("🔧 Creating Skip button template...")
            img = Image.new('RGB', (70, 32), color=(255, 255, 255))
            draw = ImageDraw.Draw(img)
            
            draw.rectangle([0, 0, 69, 31], fill=(200, 55, 55), outline=(180, 45, 45))
            
            try:
                font = ImageFont.truetype("arialbd.ttf", 16)
            except:
                try:
                    font = ImageFont.truetype("arial.ttf", 16)
                except:
                    font = ImageFont.load_default()
            
            text = "Skip"
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            x = (70 - text_width) // 2
            y = (32 - text_height) // 2
            draw.text((x, y), text, fill=(255, 255, 255), font=font)
            
            template = np.array(img)
            template_gray = cv2.cvtColor(template, cv2.COLOR_RGB2GRAY)
            self.skip_button_template = template_gray
            logging.info("✅ Skip button template created!")
        except Exception as e:
            logging.error(f"Skip button template creation error: {e}")
            self.skip_button_template = None
    
    def create_submit_button_template(self):
        """Create a template for the Submit button"""
        try:
            print("🔧 Creating Submit button template...")
            img = Image.new('RGB', (100, 40), color=(255, 255, 255))
            draw = ImageDraw.Draw(img)
            draw.rectangle([0, 0, 99, 39], fill=(220, 50, 50), outline=(200, 40, 40))
            
            try:
                font = ImageFont.truetype("arialbd.ttf", 18)
            except:
                try:
                    font = ImageFont.truetype("arial.ttf", 18)
                except:
                    font = ImageFont.load_default()
            
            draw.text((20, 10), "Submit", fill=(255, 255, 255), font=font)
            
            template = np.array(img)
            template_gray = cv2.cvtColor(template, cv2.COLOR_RGB2GRAY)
            self.submit_button_template = template_gray
            logging.info("✅ Submit button template created!")
        except Exception as e:
            logging.error(f"Submit button template creation error: {e}")
            self.submit_button_template = None
    
    def create_select_seats_template(self):
        """Create a template for the Select Seats button"""
        try:
            print("🔧 Creating Select Seats button template...")
            img = Image.new('RGB', (160, 45), color=(255, 255, 255))
            draw = ImageDraw.Draw(img)
            draw.rectangle([0, 0, 159, 44], fill=(220, 50, 50), outline=(200, 40, 40))
            
            try:
                font = ImageFont.truetype("arialbd.ttf", 18)
            except:
                try:
                    font = ImageFont.truetype("arial.ttf", 18)
                except:
                    font = ImageFont.load_default()
            
            draw.text((20, 12), "Select Seats", fill=(255, 255, 255), font=font)
            
            template = np.array(img)
            template_gray = cv2.cvtColor(template, cv2.COLOR_RGB2GRAY)
            self.select_seats_template = template_gray
            logging.info("✅ Select Seats button template created!")
        except Exception as e:
            logging.error(f"Select Seats template creation error: {e}")
            self.select_seats_template = None
    
    def get_bookmyshow_window(self):
        try:
            if self.bookmyshow_region:
                return True
            
            window_titles = [
                'BookMyShow', 'bookmyshow', 'Book My Show', 'book my show',
                'Spider-Man', 'INOX', 'PVR', 'Cinepolis'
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
                    time.sleep(0.2)
                    
                    self.bookmyshow_window = window
                    left = max(0, window.left)
                    top = max(0, window.top)
                    self.bookmyshow_region = (left, top, window.width, window.height)
                    logging.info(f"📱 Found window '{title}' at ({left}, {top})")
                    return True
            
            logging.info("ℹ️ BookMyShow window not found, using full screen")
            self.bookmyshow_region = (0, 0, self.screen_width, self.screen_height)
            return False
        except Exception as e:
            logging.error(f"Window detection error: {e}")
            self.bookmyshow_region = (0, 0, self.screen_width, self.screen_height)
            return False
    
    def capture_window_region(self, left, top, width, height):
        try:
            if self.bookmyshow_region:
                win_left, win_top, win_width, win_height = self.bookmyshow_region
                left = max(win_left, left)
                top = max(win_top, top)
                width = min(width, win_left + win_width - left)
                height = min(height, win_top + win_height - top)
            
            if width <= 0 or height <= 0:
                return None
                
            monitor = {'left': left, 'top': top, 'width': width, 'height': height}
            screenshot = self.sct.grab(monitor)
            img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
            return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        except Exception as e:
            logging.error(f"Capture error: {e}")
            return None
    
    def capture_popup(self):
        popup_width, popup_height = 900, 650
        left = self.center_x - popup_width // 2
        top = self.center_y - popup_height // 2
        self.popup_region = (left, top, popup_width, popup_height)
        return self.capture_window_region(left, top, popup_width, popup_height)
    
    def capture_window_only(self):
        try:
            if self.bookmyshow_region:
                left, top, width, height = self.bookmyshow_region
                monitor = {'left': left, 'top': top, 'width': width, 'height': height}
                screenshot = self.sct.grab(monitor)
                img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
                return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR), left, top
            else:
                monitor = {'left': 0, 'top': 0, 'width': self.screen_width, 'height': self.screen_height}
                screenshot = self.sct.grab(monitor)
                img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
                return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR), 0, 0
        except Exception as e:
            logging.error(f"Window capture error: {e}")
            return None, 0, 0
    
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
        try:
            x = num_data['left']
            y = num_data['top']
            w = num_data['width']
            h = num_data['height']
            
            roi = search_area[
                max(0, y - 10):min(search_area.shape[0], y + h + 10),
                max(0, x - 15):min(search_area.shape[1], x + w + 15)
            ]
            
            if roi.size == 0:
                return False
            
            hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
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
            
            if red_pixel_count > 50 or red_ratio > 0.08:
                return True
            return False
        except Exception as e:
            logging.error(f"Red background check error: {e}")
            return False
    
    # ================================================================
    # SEAT SELECTION (UNCHANGED)
    # ================================================================
    
    def detect_popup(self):
        try:
            if self.booking_completed:
                return False
                
            self.get_bookmyshow_window()
            popup_img = self.capture_popup()
            if popup_img is None:
                self.popup_detected = False
                return False
            
            gray = cv2.cvtColor(popup_img, cv2.COLOR_BGR2GRAY)
            avg_brightness = np.mean(gray)
            if avg_brightness < 50:
                self.popup_detected = False
                return False
            
            if self.template_loaded:
                h, w = popup_img.shape[:2]
                seat_y_start = int(h * 0.25)
                seat_y_end = int(h * 0.55)
                seat_x_start = int(w * 0.05)
                seat_x_end = int(w * 0.95)
                
                seat_area = popup_img[seat_y_start:seat_y_end, seat_x_start:seat_x_end]
                gray_seat = cv2.cvtColor(seat_area, cv2.COLOR_BGR2GRAY)
                
                match_found = False
                for num, template in self.seat_templates.items():
                    result = cv2.matchTemplate(gray_seat, template, cv2.TM_CCOEFF_NORMED)
                    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                    if max_val > 0.4:
                        match_found = True
                        break
                
                if match_found:
                    if not self.popup_detected:
                        self.popup_detected = True
                        logging.info("✅ Seat selection popup detected!")
                        self.find_seat_positions(popup_img)
                        self.find_select_seats_button(popup_img)
                    return True
            
            self.popup_detected = False
            return False
        except Exception as e:
            logging.error(f"Popup detection error: {e}")
            self.popup_detected = False
            return False
    
    def find_seat_positions(self, popup_img):
        """Accurate seat position detection using multiple methods"""
        try:
            h, w = popup_img.shape[:2]
            left, top, _, _ = self.popup_region if self.popup_region else (0, 0, 0, 0)
            
            seat_y_start = int(h * 0.22)
            seat_y_end = int(h * 0.58)
            seat_x_start = int(w * 0.02)
            seat_x_end = int(w * 0.98)
            
            seat_area = popup_img[seat_y_start:seat_y_end, seat_x_start:seat_x_end]
            gray_seat = cv2.cvtColor(seat_area, cv2.COLOR_BGR2GRAY)
            
            # Template Matching
            template_positions = {}
            for num, template in self.seat_templates.items():
                result = cv2.matchTemplate(gray_seat, template, cv2.TM_CCOEFF_NORMED)
                min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                
                if max_val > 0.35:
                    x, y = max_loc
                    h_t, w_t = template.shape
                    center_x = x + w_t // 2
                    center_y = y + h_t // 2
                    screen_x = left + seat_x_start + center_x
                    screen_y = top + seat_y_start + center_y
                    template_positions[num] = (screen_x, screen_y)
                    logging.info(f"🎯 Template matched seat {num} at ({screen_x}, {screen_y})")
            
            # OCR Detection
            ocr_positions = {}
            custom_config = r'--psm 6 -c tessedit_char_whitelist=0123456789'
            
            for img_gray in [gray_seat, cv2.adaptiveThreshold(gray_seat, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)]:
                data = pytesseract.image_to_data(img_gray, config=custom_config,
                                               output_type=pytesseract.Output.DICT)
                
                for i in range(len(data['text'])):
                    text = data['text'][i].strip()
                    if text.isdigit():
                        num = int(text)
                        if 1 <= num <= 10:
                            x = data['left'][i] + data['width'][i] // 2
                            y = data['top'][i] + data['height'][i] // 2
                            conf = data['conf'][i] if 'conf' in data else 50
                            
                            if conf > 30:
                                screen_x = left + seat_x_start + x
                                screen_y = top + seat_y_start + y
                                ocr_positions[num] = (screen_x, screen_y)
                                logging.info(f"🎯 OCR detected seat {num} at ({screen_x}, {screen_y})")
            
            # Combine positions
            final_positions = {}
            
            if len(ocr_positions) >= 3 and len(template_positions) >= 3:
                for num, ocr_pos in ocr_positions.items():
                    if num in template_positions:
                        tx, ty = template_positions[num]
                        ox, oy = ocr_pos
                        avg_x = int((tx * 0.6 + ox * 0.4))
                        avg_y = int((ty * 0.6 + oy * 0.4))
                        final_positions[num] = (avg_x, avg_y)
                        logging.info(f"✅ Combined seat {num} at ({avg_x}, {avg_y})")
                    else:
                        final_positions[num] = ocr_pos
            elif len(ocr_positions) >= 5:
                final_positions = ocr_positions
            elif len(template_positions) >= 5:
                final_positions = template_positions
            
            # Dynamic fallback
            if len(final_positions) < 5:
                logging.warning("⚠️ Insufficient positions detected, using dynamic calculation...")
                
                sorted_ocr = sorted(ocr_positions.items(), key=lambda x: x[1][0])
                sorted_template = sorted(template_positions.items(), key=lambda x: x[1][0])
                base_positions = sorted_ocr if len(sorted_ocr) >= len(sorted_template) else sorted_template
                
                if len(base_positions) >= 3:
                    spacings = []
                    for i in range(1, len(base_positions)):
                        spacing = base_positions[i][1][0] - base_positions[i-1][1][0]
                        if 30 < spacing < 150:
                            spacings.append(spacing)
                    
                    if spacings:
                        avg_spacing = sum(spacings) / len(spacings)
                        start_x = base_positions[0][1][0]
                        start_y = base_positions[0][1][1]
                        
                        for num in range(1, 11):
                            x = start_x + (num - 1) * avg_spacing
                            y = start_y
                            final_positions[num] = (int(x), int(y))
                            logging.info(f"📐 Calculated seat {num} at ({int(x)}, {int(y)})")
                    else:
                        final_positions = self.get_default_positions()
                else:
                    final_positions = self.get_default_positions()
            
            # Ensure all positions 1-10 exist
            for num in range(1, 11):
                if num not in final_positions:
                    if num in template_positions:
                        final_positions[num] = template_positions[num]
                    elif num in ocr_positions:
                        final_positions[num] = ocr_positions[num]
                    else:
                        spacing = 52
                        start_x = self.center_x - 5 * spacing
                        start_y = self.center_y - 50
                        final_positions[num] = (start_x + (num - 1) * spacing, start_y)
            
            self.seat_positions = final_positions
            logging.info(f"✅ Final positions for {len(final_positions)} seats")
            
        except Exception as e:
            logging.error(f"Seat detection error: {e}")
            self.seat_positions = self.get_default_positions()
    
    def get_default_positions(self):
        positions = {}
        spacing = 52
        start_x = self.center_x - 5 * spacing
        start_y = self.center_y - 50
        for i in range(1, 11):
            positions[i] = (start_x + (i-1) * spacing, start_y)
        return positions
    
    def get_seat_position(self, seat_number):
        if not self.seat_positions:
            self.seat_positions = self.get_default_positions()
        return self.seat_positions.get(seat_number)
    
    def click_seat(self, seat_number):
        try:
            if self.popup_detected:
                popup_img = self.capture_popup()
                if popup_img is not None:
                    self.find_seat_positions(popup_img)
            
            pos = self.get_seat_position(seat_number)
            if pos:
                x, y = pos
                logging.info(f"🎯 Clicking seat {seat_number} at ({x}, {y})")
                
                pyautogui.moveTo(x, y, duration=0.2)
                time.sleep(0.1)
                pyautogui.click()
                time.sleep(0.1)
                
                time.sleep(0.3)
                selected = self.detect_currently_selected_seat()
                if selected == seat_number:
                    logging.info(f"✅ Seat {seat_number} successfully selected!")
                    self.currently_selected_seat = seat_number
                    return True
                else:
                    logging.info(f"⚠️ Seat {seat_number} not confirmed, trying offset click...")
                    pyautogui.moveTo(x + 5, y + 5, duration=0.1)
                    time.sleep(0.05)
                    pyautogui.click()
                    time.sleep(0.3)
                    
                    selected = self.detect_currently_selected_seat()
                    if selected == seat_number:
                        logging.info(f"✅ Seat {seat_number} successfully selected (offset)!")
                        self.currently_selected_seat = seat_number
                        return True
                    else:
                        logging.warning(f"⚠️ Seat {seat_number} selection not confirmed")
                        return True
            else:
                logging.error(f"❌ Could not find seat {seat_number}")
                return False
        except Exception as e:
            logging.error(f"Click error: {e}")
            return False
    
    def detect_currently_selected_seat(self):
        try:
            logging.info("🔍 Detecting currently selected seat...")
            
            popup_img = self.capture_popup()
            if popup_img is None:
                return None
            
            h, w = popup_img.shape[:2]
            left, top, _, _ = self.popup_region if self.popup_region else (0, 0, 0, 0)
            
            seat_y_start = int(h * 0.22)
            seat_y_end = int(h * 0.58)
            seat_x_start = int(w * 0.02)
            seat_x_end = int(w * 0.98)
            
            seat_area = popup_img[seat_y_start:seat_y_end, seat_x_start:seat_x_end]
            gray_seat = cv2.cvtColor(seat_area, cv2.COLOR_BGR2GRAY)
            
            custom_config = r'--psm 6 -c tessedit_char_whitelist=0123456789'
            data = pytesseract.image_to_data(gray_seat, config=custom_config,
                                           output_type=pytesseract.Output.DICT)
            
            hsv = cv2.cvtColor(seat_area, cv2.COLOR_BGR2HSV)
            lower_red1 = np.array([0, 50, 50])
            upper_red1 = np.array([10, 255, 255])
            lower_red2 = np.array([160, 50, 50])
            upper_red2 = np.array([180, 255, 255])
            
            mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
            mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
            red_mask = mask1 + mask2
            
            selected_seat = None
            
            for i in range(len(data['text'])):
                text = data['text'][i].strip()
                if text.isdigit():
                    num = int(text)
                    if 1 <= num <= 10:
                        x = data['left'][i]
                        y = data['top'][i]
                        w_num = data['width'][i]
                        h_num = data['height'][i]
                        
                        x_start = max(0, x - 10)
                        y_start = max(0, y - 10)
                        x_end = min(red_mask.shape[1], x + w_num + 10)
                        y_end = min(red_mask.shape[0], y + h_num + 10)
                        
                        red_ratio = 0
                        if x_start < x_end and y_start < y_end:
                            roi_red = red_mask[y_start:y_end, x_start:x_end]
                            red_pixels = np.sum(roi_red > 0)
                            total_pixels = roi_red.shape[0] * roi_red.shape[1] if roi_red.size > 0 else 1
                            red_ratio = red_pixels / total_pixels
                        
                        text_color = self.check_text_color(
                            seat_area,
                            x, y, w_num, h_num
                        )
                        
                        if red_ratio > 0.1 and text_color == 'white':
                            selected_seat = num
                            logging.info(f"✅ Currently selected seat: {num}")
                            self.currently_selected_seat = num
                            return num
                        
                        if red_ratio > 0.15:
                            selected_seat = num
                            logging.info(f"✅ Currently selected seat (by red only): {num}")
                            self.currently_selected_seat = num
                            return num
            
            logging.info("ℹ️ No currently selected seat detected")
            return None
        except Exception as e:
            logging.error(f"Selected seat detection error: {e}")
            return None
    
    # ================================================================
    # SELECT SEATS BUTTON (UNCHANGED)
    # ================================================================
    
    def find_select_seats_button(self, popup_img):
        """Find the red Select Seats button at the bottom of the popup"""
        try:
            h, w = popup_img.shape[:2]
            left, top, _, _ = self.popup_region if self.popup_region else (0, 0, 0, 0)
            
            button_y_start = int(h * 0.78)
            button_y_end = int(h * 0.98)
            button_x_start = int(w * 0.20)
            button_x_end = int(w * 0.80)
            
            button_area = popup_img[button_y_start:button_y_end, button_x_start:button_x_end]
            
            if button_area.size == 0:
                self.button_position = (self.center_x, self.center_y + 220)
                logging.warning("⚠️ Button area empty, using fallback position")
                return
            
            hsv = cv2.cvtColor(button_area, cv2.COLOR_BGR2HSV)
            lower_red1 = np.array([0, 40, 40])
            upper_red1 = np.array([10, 255, 255])
            lower_red2 = np.array([160, 40, 40])
            upper_red2 = np.array([180, 255, 255])
            
            mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
            mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
            red_mask = mask1 + mask2
            
            kernel = np.ones((5, 5), np.uint8)
            red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_CLOSE, kernel)
            red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_OPEN, kernel)
            
            contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            best_contour = None
            best_area = 0
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if 300 < area < 8000:
                    bx, by, bw, bh = cv2.boundingRect(contour)
                    if bw > bh * 0.5 and bw < bh * 5:
                        if area > best_area:
                            best_area = area
                            best_contour = contour
            
            if best_contour is not None:
                bx, by, bw, bh = cv2.boundingRect(best_contour)
                button_x = left + button_x_start + bx + (bw // 2)
                button_y = top + button_y_start + by + (bh // 2)
                
                if button_y > top + int(h * 0.75):
                    self.button_position = (button_x, button_y)
                    logging.info(f"✅ Found Select Seats button (red) at ({button_x}, {button_y})")
                    return
            
            bottom_roi = popup_img[button_y_start:button_y_end, :]
            gray_bottom = cv2.cvtColor(bottom_roi, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray_bottom, 150, 255, cv2.THRESH_BINARY)
            data = pytesseract.image_to_data(thresh, output_type=pytesseract.Output.DICT)
            
            for i in range(len(data['text'])):
                word = data['text'][i].strip().lower()
                if "select" in word or "seats" in word or "book" in word:
                    text_x = data['left'][i]
                    text_y = data['top'][i]
                    text_w = data['width'][i]
                    text_h = data['height'][i]
                    
                    button_x = left + text_x + text_w // 2
                    button_y = top + button_y_start + text_y + text_h // 2 + 5
                    
                    if button_y > top + int(h * 0.75):
                        self.button_position = (button_x, button_y)
                        logging.info(f"✅ Found Select Seats button via OCR at ({button_x}, {button_y})")
                        return
            
            fallback_x = left + w // 2
            fallback_y = top + int(h * 0.87)
            self.button_position = (fallback_x, fallback_y)
            logging.info(f"⚠️ Using fallback button position: ({fallback_x}, {fallback_y})")
            
        except Exception as e:
            logging.error(f"Select Seats button error: {e}")
            self.button_position = (self.center_x, self.center_y + 220)
    
    def get_button_position(self):
        return self.button_position if self.button_position else (self.center_x, self.center_y + 220)
    
    def click_select_button(self):
        try:
            popup_img = self.capture_popup()
            if popup_img is not None:
                self.find_select_seats_button(popup_img)
            
            x, y = self.get_button_position()
            logging.info(f"🎯 Clicking Select Seats at ({x}, {y})")
            
            pyautogui.moveTo(x, y, duration=0.3)
            time.sleep(0.2)
            pyautogui.click()
            time.sleep(0.2)
            
            logging.info("✅ Clicked Select Seats")
            time.sleep(2)
            return True
        except Exception as e:
            logging.error(f"Button click error: {e}")
            return False
    
    # ================================================================
    # PAY BUTTON DETECTION (UNCHANGED)
    # ================================================================
    
    def detect_pay_rectangle(self):
        try:
            logging.info("💰 Looking for Pay rectangle...")
            
            self.get_bookmyshow_window()
            window_img, offset_x, offset_y = self.capture_window_only()
            if window_img is None:
                return None
            
            h, w = window_img.shape[:2]
            
            bottom_y_start = int(h * 0.80)
            bottom_y_end = h
            bottom_x_start = int(w * 0.20)
            bottom_x_end = int(w * 0.80)
            
            bottom_center = window_img[bottom_y_start:bottom_y_end, bottom_x_start:bottom_x_end]
            if bottom_center.size == 0:
                return None
            
            gray_bottom = cv2.cvtColor(bottom_center, cv2.COLOR_BGR2GRAY)
            
            if self.pay_button_template is not None:
                result = cv2.matchTemplate(gray_bottom, self.pay_button_template, cv2.TM_CCOEFF_NORMED)
                min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                
                if max_val > 0.35:
                    x, y = max_loc
                    h_t, w_t = self.pay_button_template.shape
                    center_x = x + w_t // 2
                    center_y = y + h_t // 2
                    
                    click_x = offset_x + bottom_x_start + center_x
                    click_y = offset_y + bottom_y_start + center_y
                    
                    logging.info(f"✅ Found Pay button at ({click_x}, {click_y})")
                    return (click_x, click_y)
            
            return None
        except Exception as e:
            logging.error(f"Pay button detection error: {e}")
            return None
    
    def click_pay_rectangle(self, position):
        try:
            if position:
                x, y = position
                logging.info(f"💰 Clicking Pay rectangle at ({x}, {y})")
                pyautogui.moveTo(x, y, duration=0.1)
                time.sleep(0.1)
                pyautogui.click()
                logging.info("✅ Pay rectangle clicked")
                self.pay_clicked = True
                time.sleep(1.0)
                return True
            return False
        except Exception as e:
            logging.error(f"Pay rectangle click error: {e}")
            return False
    
    # ================================================================
    # TERMS & CONDITIONS - ACCEPT BUTTON (UNCHANGED)
    # ================================================================
    
    def detect_and_click_accept(self):
        try:
            logging.info("📋 Looking for Terms & Conditions popup...")
            
            popup_img = self.capture_popup()
            if popup_img is None:
                return False
            
            gray = cv2.cvtColor(popup_img, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
            text = pytesseract.image_to_string(thresh)
            
            if "Terms" not in text and "Conditions" not in text:
                return False
            
            logging.info("📋 Terms & Conditions popup detected!")
            
            h, w = popup_img.shape[:2]
            left, top, _, _ = self.popup_region if self.popup_region else (0, 0, 0, 0)
            
            if self.accept_button_template is not None:
                result = cv2.matchTemplate(gray, self.accept_button_template, cv2.TM_CCOEFF_NORMED)
                min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                
                if max_val > 0.35:
                    x, y = max_loc
                    h_t, w_t = self.accept_button_template.shape
                    center_x = x + w_t // 2
                    center_y = y + h_t // 2
                    
                    click_x = left + center_x
                    click_y = top + center_y
                    
                    logging.info(f"✅ Found Accept button at ({click_x}, {click_y})")
                    pyautogui.moveTo(click_x, click_y, duration=0.15)
                    time.sleep(0.1)
                    pyautogui.click()
                    logging.info("✅ Clicked Accept!")
                    time.sleep(0.5)
                    return True
            
            data = pytesseract.image_to_data(thresh, output_type=pytesseract.Output.DICT)
            for i in range(len(data['text'])):
                if data['text'][i].strip().lower() == "accept":
                    x = left + data['left'][i] + data['width'][i] // 2
                    y = top + data['top'][i] + data['height'][i] // 2
                    logging.info(f"✅ Found 'Accept' via OCR at ({x}, {y})")
                    pyautogui.moveTo(x, y, duration=0.15)
                    time.sleep(0.1)
                    pyautogui.click()
                    logging.info("✅ Clicked Accept!")
                    time.sleep(0.5)
                    return True
            
            click_x = left + int(w * 0.85)
            click_y = top + int(h * 0.92)
            logging.info(f"⚠️ Fallback: Clicking at ({click_x}, {click_y})")
            pyautogui.moveTo(click_x, click_y, duration=0.15)
            time.sleep(0.1)
            pyautogui.click()
            logging.info("✅ Fallback click executed")
            time.sleep(0.5)
            return True
        except Exception as e:
            logging.error(f"Accept button error: {e}")
            return False
    
    # ================================================================
    # FOOD & BEVERAGES - SKIP BUTTON (UNCHANGED - WORKING)
    # ================================================================
    
    def detect_and_click_skip(self):
        """
        Find and click the Skip button on the Food & Beverages page.
        The Skip button is a red rectangle with white "Skip" text at the top-right corner
        of the BookMyShow window content.
        """
        try:
            logging.info("🍿 Looking for Food & Beverages page...")
            
            self.get_bookmyshow_window()
            
            logging.info("⏳ Waiting for Food & Beverages page to load...")
            
            page_loaded = False
            max_wait_attempts = 15
            
            for attempt in range(max_wait_attempts):
                time.sleep(0.5)
                
                window_img, offset_x, offset_y = self.capture_window_only()
                if window_img is None:
                    logging.warning(f"⚠️ Attempt {attempt + 1}: Could not capture window")
                    continue
                
                h, w = window_img.shape[:2]
                
                gray = cv2.cvtColor(window_img, cv2.COLOR_BGR2GRAY)
                _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
                full_text = pytesseract.image_to_string(thresh)
                
                if "Grab a Bite" in full_text or "Popcorn" in full_text or "Beverages" in full_text:
                    logging.info(f"✅ Food & Beverages page detected on attempt {attempt + 1}")
                    page_loaded = True
                    break
                else:
                    logging.info(f"⏳ Attempt {attempt + 1}: Page not loaded yet...")
            
            if not page_loaded:
                logging.warning("⚠️ Food & Beverages page not detected after waiting")
                time.sleep(2)
                window_img, offset_x, offset_y = self.capture_window_only()
                if window_img is None:
                    return False
            
            if window_img is None:
                logging.warning("⚠️ Could not capture BookMyShow window")
                return False
            
            h, w = window_img.shape[:2]
            logging.info(f"📐 BMS Window: {w}x{h}, offset: ({offset_x}, {offset_y})")
            
            search_x_start = int(w * 0.70)
            search_x_end = w
            search_y_start = 0
            search_y_end = int(h * 0.15)
            
            search_area = window_img[search_y_start:search_y_end, search_x_start:search_x_end]
            
            if search_area.size == 0:
                logging.warning("⚠️ Search area is empty")
                return False
            
            hsv_search = cv2.cvtColor(search_area, cv2.COLOR_BGR2HSV)
            
            lower_red1 = np.array([0, 40, 40])
            upper_red1 = np.array([10, 255, 255])
            lower_red2 = np.array([160, 40, 40])
            upper_red2 = np.array([180, 255, 255])
            
            mask1 = cv2.inRange(hsv_search, lower_red1, upper_red1)
            mask2 = cv2.inRange(hsv_search, lower_red2, upper_red2)
            red_mask = mask1 + mask2
            
            kernel = np.ones((3, 3), np.uint8)
            red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_CLOSE, kernel)
            red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_OPEN, kernel)
            
            contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            rightmost_contour = None
            rightmost_x = -1
            best_area = 0
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if 80 < area < 3000:
                    bx, by, bw, bh = cv2.boundingRect(contour)
                    if bw > bh * 0.5 and bw < bh * 5:
                        if bx + bw > rightmost_x:
                            rightmost_x = bx + bw
                            rightmost_contour = contour
                            best_area = area
            
            if rightmost_contour is not None:
                bx, by, bw, bh = cv2.boundingRect(rightmost_contour)
                
                click_x = offset_x + search_x_start + bx + (bw // 2)
                click_y = offset_y + search_y_start + by + (bh // 2)
                
                logging.info(f"✅ Found Skip button (red) at ({click_x}, {click_y})")
                logging.info(f"   Button size: {bw}x{bh}, area: {best_area}")
                
                pyautogui.moveTo(click_x, click_y, duration=0.2)
                time.sleep(0.1)
                pyautogui.click()
                logging.info("✅ Clicked Skip!")
                time.sleep(0.5)
                return True
            
            gray_search = cv2.cvtColor(search_area, cv2.COLOR_BGR2GRAY)
            custom_config = r'--psm 6 -c tessedit_char_whitelist=SkipXskipx'
            data = pytesseract.image_to_data(gray_search, config=custom_config,
                                           output_type=pytesseract.Output.DICT)
            
            for i in range(len(data['text'])):
                word = data['text'][i].strip().lower()
                if word in ['skip', 'x'] or 'skip' in word:
                    x = offset_x + search_x_start + data['left'][i] + data['width'][i] // 2
                    y = offset_y + search_y_start + data['top'][i] + data['height'][i] // 2
                    logging.info(f"✅ Found 'Skip' via OCR at ({x}, {y})")
                    pyautogui.moveTo(x, y, duration=0.2)
                    time.sleep(0.1)
                    pyautogui.click()
                    logging.info("✅ Clicked Skip!")
                    time.sleep(0.5)
                    return True
            
            if self.skip_button_template is not None:
                result = cv2.matchTemplate(gray_search, self.skip_button_template, cv2.TM_CCOEFF_NORMED)
                min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                
                if max_val > 0.3:
                    x, y = max_loc
                    h_t, w_t = self.skip_button_template.shape
                    center_x = x + w_t // 2
                    center_y = y + h_t // 2
                    
                    click_x = offset_x + search_x_start + center_x
                    click_y = offset_y + search_y_start + center_y
                    
                    logging.info(f"✅ Found Skip button via template at ({click_x}, {click_y})")
                    pyautogui.moveTo(click_x, click_y, duration=0.2)
                    time.sleep(0.1)
                    pyautogui.click()
                    logging.info("✅ Clicked Skip!")
                    time.sleep(0.5)
                    return True
            
            if self.bookmyshow_region:
                win_left, win_top, win_width, win_height = self.bookmyshow_region
                click_x = win_left + int(win_width * 0.92)
                click_y = win_top + int(win_height * 0.06)
                
                logging.info(f"⚠️ Fallback: Clicking top-right of BMS at ({click_x}, {click_y})")
                pyautogui.moveTo(click_x, click_y, duration=0.2)
                time.sleep(0.1)
                pyautogui.click()
                logging.info("✅ Fallback skip click executed")
                time.sleep(0.5)
                return True
            
            logging.warning("⚠️ Could not find Skip button")
            return False
            
        except Exception as e:
            logging.error(f"Skip button error: {e}")
            return False
    
    # ================================================================
    # CONTACT DETAILS (FIXED)
    # ================================================================
    
    def detect_contact_popup(self):
        try:
            logging.info("📝 Checking for Contact Details popup...")
            
            popup_img = self.capture_popup()
            if popup_img is None:
                logging.info("ℹ️ No popup image captured")
                return False
            
            gray = cv2.cvtColor(popup_img, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
            text = pytesseract.image_to_string(thresh)
            
            text_lower = text.lower()
            keywords = ["contact", "email", "mobile", "phone", "details", "ticket"]
            
            for keyword in keywords:
                if keyword in text_lower:
                    logging.info(f"📝 Found Contact Details popup (keyword: '{keyword}')")
                    return True
            
            # Also check for "Submit" which appears on the contact popup
            if "submit" in text_lower:
                logging.info("📝 Found Contact Details popup (keyword: 'submit')")
                return True
            
            logging.info("ℹ️ Not a Contact Details popup")
            return False
            
        except Exception as e:
            logging.error(f"Contact popup detection error: {e}")
            return False
    
    def fill_contact_details(self, email=None, phone=None):
        """
        FIXED: Fill contact details with better field detection.
        The Contact Details popup has two fields:
        - Email field (labeled "Your email")
        - Mobile Number field (labeled "Mobile Number")
        """
        try:
            if not email and not phone:
                logging.info("📝 No contact details provided, skipping")
                return True
            
            logging.info("📝 Filling Contact Details...")
            
            # Get the popup - wait a moment for it to fully render
            time.sleep(1)
            popup_img = self.capture_popup()
            if popup_img is None:
                logging.warning("⚠️ Could not capture Contact Details popup")
                return False
            
            h, w = popup_img.shape[:2]
            left, top, _, _ = self.popup_region if self.popup_region else (0, 0, 0, 0)
            
            logging.info(f"📐 Popup size: {w}x{h}, offset: ({left}, {top})")
            
            # ============================================================
            # METHOD 1: OCR to find field labels and positions
            # ============================================================
            gray = cv2.cvtColor(popup_img, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
            data = pytesseract.image_to_data(thresh, output_type=pytesseract.Output.DICT)
            
            email_x = None
            email_y = None
            phone_x = None
            phone_y = None
            submit_x = None
            submit_y = None
            
            for i in range(len(data['text'])):
                word = data['text'][i].strip().lower()
                
                # Find email label
                if word == "email" or "email" in word or "your email" in word:
                    email_x = left + data['left'][i] + data['width'][i] // 2
                    email_y = top + data['top'][i] + data['height'][i] + 35
                    logging.info(f"📧 Found 'Email' label at ({email_x}, {email_y})")
                
                # Find mobile/phone label
                if word == "mobile" or "phone" in word or "number" in word or "mobile number" in word:
                    phone_x = left + data['left'][i] + data['width'][i] // 2
                    phone_y = top + data['top'][i] + data['height'][i] + 35
                    logging.info(f"📱 Found 'Mobile' label at ({phone_x}, {phone_y})")
                
                # Find submit button
                if word == "submit" or "submit" in word:
                    submit_x = left + data['left'][i] + data['width'][i] // 2
                    submit_y = top + data['top'][i] + data['height'][i] // 2 + 10
                    logging.info(f"✅ Found 'Submit' label at ({submit_x}, {submit_y})")
            
            # ============================================================
            # METHOD 2: If OCR didn't find labels, use position-based detection
            # ============================================================
            
            # Email field is typically at ~30% height from top, centered
            if email_x is None and email:
                email_x = left + w // 2
                email_y = top + int(h * 0.28)
                logging.info(f"📧 Using fallback email position: ({email_x}, {email_y})")
            
            # Phone field is typically at ~45% height from top, centered
            if phone_x is None and phone:
                phone_x = left + w // 2
                phone_y = top + int(h * 0.45)
                logging.info(f"📱 Using fallback phone position: ({phone_x}, {phone_y})")
            
            # Submit button is at the bottom, centered
            if submit_x is None:
                submit_x = left + w // 2
                submit_y = top + int(h * 0.88)
                logging.info(f"📝 Using fallback submit position: ({submit_x}, {submit_y})")
            
            # ============================================================
            # STEP 1: Fill Email
            # ============================================================
            if email and email_x is not None:
                logging.info(f"📧 Clicking email field at ({email_x}, {email_y})")
                pyautogui.moveTo(email_x, email_y, duration=0.2)
                time.sleep(0.2)
                pyautogui.click()
                time.sleep(0.2)
                
                # Clear existing text and type new email
                pyautogui.hotkey('ctrl', 'a')
                time.sleep(0.1)
                pyautogui.press('delete')
                time.sleep(0.1)
                pyautogui.write(email)
                time.sleep(0.2)
                logging.info(f"✅ Email filled: {email}")
            
            # ============================================================
            # STEP 2: Fill Phone
            # ============================================================
            if phone and phone_x is not None:
                logging.info(f"📱 Clicking phone field at ({phone_x}, {phone_y})")
                pyautogui.moveTo(phone_x, phone_y, duration=0.2)
                time.sleep(0.2)
                pyautogui.click()
                time.sleep(0.2)
                
                # Clear existing text and type new phone
                pyautogui.hotkey('ctrl', 'a')
                time.sleep(0.1)
                pyautogui.press('delete')
                time.sleep(0.1)
                pyautogui.write(phone)
                time.sleep(0.2)
                logging.info(f"✅ Phone filled: {phone}")
            
            # ============================================================
            # STEP 3: Store submit position for later use
            # ============================================================
            if submit_x is not None:
                self.submit_position = (submit_x, submit_y)
                logging.info(f"📝 Submit button position stored: ({submit_x}, {submit_y})")
            else:
                self.submit_position = (left + w // 2, top + int(h * 0.88))
                logging.info(f"📝 Submit fallback position stored: {self.submit_position}")
            
            return True
            
        except Exception as e:
            logging.error(f"Contact details fill error: {e}")
            return False
    
    def click_submit_button(self):
        """
        FIXED: Click Submit button using stored position or detection.
        """
        try:
            logging.info("📝 Looking for Submit button...")
            
            # Try to detect Submit button first
            popup_img = self.capture_popup()
            if popup_img is not None:
                h, w = popup_img.shape[:2]
                left, top, _, _ = self.popup_region if self.popup_region else (0, 0, 0, 0)
                
                gray = cv2.cvtColor(popup_img, cv2.COLOR_BGR2GRAY)
                _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
                data = pytesseract.image_to_data(thresh, output_type=pytesseract.Output.DICT)
                
                for i in range(len(data['text'])):
                    word = data['text'][i].strip().lower()
                    if word == "submit" or "submit" in word:
                        click_x = left + data['left'][i] + data['width'][i] // 2
                        click_y = top + data['top'][i] + data['height'][i] // 2 + 10
                        logging.info(f"✅ Found 'Submit' via OCR at ({click_x}, {click_y})")
                        pyautogui.moveTo(click_x, click_y, duration=0.2)
                        time.sleep(0.1)
                        pyautogui.click()
                        logging.info("✅ Clicked Submit!")
                        time.sleep(0.5)
                        return True
                
                # Try red button detection at bottom
                button_y_start = int(h * 0.75)
                button_y_end = h
                button_x_start = int(w * 0.20)
                button_x_end = int(w * 0.80)
                
                button_roi = popup_img[button_y_start:button_y_end, button_x_start:button_x_end]
                
                if button_roi.size > 0:
                    hsv = cv2.cvtColor(button_roi, cv2.COLOR_BGR2HSV)
                    lower_red1 = np.array([0, 40, 40])
                    upper_red1 = np.array([10, 255, 255])
                    lower_red2 = np.array([160, 40, 40])
                    upper_red2 = np.array([180, 255, 255])
                    
                    mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
                    mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
                    red_mask = mask1 + mask2
                    
                    contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                    
                    if contours:
                        largest = max(contours, key=cv2.contourArea)
                        area = cv2.contourArea(largest)
                        
                        if area > 200:
                            bx, by, bw, bh = cv2.boundingRect(largest)
                            click_x = left + button_x_start + bx + bw // 2
                            click_y = top + button_y_start + by + bh // 2
                            logging.info(f"✅ Found Submit button (red) at ({click_x}, {click_y})")
                            pyautogui.moveTo(click_x, click_y, duration=0.2)
                            time.sleep(0.1)
                            pyautogui.click()
                            logging.info("✅ Clicked Submit!")
                            time.sleep(0.5)
                            return True
            
            # ============================================================
            # Use stored submit position from fill_contact_details
            # ============================================================
            if hasattr(self, 'submit_position') and self.submit_position:
                click_x, click_y = self.submit_position
                logging.info(f"📝 Using stored submit position: ({click_x}, {click_y})")
                pyautogui.moveTo(click_x, click_y, duration=0.2)
                time.sleep(0.1)
                pyautogui.click()
                logging.info("✅ Clicked Submit!")
                time.sleep(0.5)
                return True
            
            # ============================================================
            # Final fallback - click bottom center of popup
            # ============================================================
            if self.popup_region:
                left, top, _, _ = self.popup_region
                click_x = left + 420
                click_y = top + 440
                logging.info(f"⚠️ Final fallback: Clicking at ({click_x}, {click_y})")
                pyautogui.moveTo(click_x, click_y, duration=0.2)
                time.sleep(0.1)
                pyautogui.click()
                logging.info("✅ Fallback submit clicked")
                time.sleep(0.5)
                return True
            
            logging.warning("⚠️ Could not click Submit button")
            return False
            
        except Exception as e:
            logging.error(f"Submit button error: {e}")
            return False
    
    def set_booking_completed(self, completed=True):
        self.booking_completed = completed


# ================================================================
# MAIN CLASS (UNCHANGED)
# ================================================================

class BookingAutomation:
    def __init__(self):
        self.vision = VisionEngine()
        self.seats_selected = []
        self.pay_clicked = False
        logging.info("Booking Automation initialized")
    
    def is_popup_visible(self):
        return self.vision.detect_popup()
    
    def detect_current_seat(self):
        return self.vision.detect_currently_selected_seat()
    
    def click_seat(self, seat_number):
        result = self.vision.click_seat(seat_number)
        if result:
            if seat_number not in self.seats_selected:
                self.seats_selected.append(seat_number)
        return result
    
    def click_select_button(self):
        return self.vision.click_select_button()
    
    def detect_pay_rectangle(self):
        return self.vision.detect_pay_rectangle()
    
    def click_pay_rectangle(self, pos=None):
        if pos is None:
            pos = self.vision.detect_pay_rectangle()
        if pos:
            result = self.vision.click_pay_rectangle(pos)
            if result:
                self.pay_clicked = True
            return result
        return False
    
    def handle_terms_and_conditions(self):
        return self.vision.detect_and_click_accept()
    
    def handle_food_and_beverages(self):
        return self.vision.detect_and_click_skip()
    
    def handle_contact_details(self, email=None, phone=None):
        if not self.vision.detect_contact_popup():
            logging.info("ℹ️ No Contact Details popup found")
            return True
        return self.vision.fill_contact_details(email, phone)
    
    def click_submit(self):
        return self.vision.click_submit_button()
    
    def complete_post_booking_flow(self, email=None, phone=None):
        logging.info("🔄 Starting post-booking flow...")
        time.sleep(2)
        
        if not self.pay_clicked:
            logging.info("💰 Looking for Pay button...")
            for attempt in range(8):
                pos = self.detect_pay_rectangle()
                if pos:
                    logging.info(f"✅ Pay button found on attempt {attempt + 1}")
                    if self.click_pay_rectangle(pos):
                        self.pay_clicked = True
                        break
                time.sleep(1.5)
            else:
                logging.warning("⚠️ Pay button not found after 8 attempts")
        
        time.sleep(1)
        logging.info("📋 Looking for Terms & Conditions...")
        if self.handle_terms_and_conditions():
            logging.info("✅ Accepted Terms & Conditions")
        
        time.sleep(1)
        logging.info("🍿 Looking for Food & Beverages...")
        if self.handle_food_and_beverages():
            logging.info("✅ Skipped Food & Beverages")
        else:
            logging.warning("⚠️ Could not skip Food & Beverages, trying fallback...")
            if self.vision.bookmyshow_region:
                win_left, win_top, win_width, win_height = self.vision.bookmyshow_region
                click_x = win_left + int(win_width * 0.92)
                click_y = win_top + int(win_height * 0.06)
                pyautogui.moveTo(click_x, click_y, duration=0.15)
                time.sleep(0.1)
                pyautogui.click()
                logging.info("✅ Fallback skip click executed")
                time.sleep(0.5)
        
        time.sleep(1)
        logging.info("📝 Looking for Contact Details...")
        if self.vision.detect_contact_popup():
            logging.info("📝 Contact Details popup detected")
            if self.handle_contact_details(email, phone):
                logging.info("✅ Contact details filled")
            time.sleep(0.5)
            if self.click_submit():
                logging.info("✅ Submit button clicked")
            else:
                logging.warning("⚠️ Could not click Submit, trying fallback...")
                if self.vision.popup_region:
                    left, top, _, _ = self.vision.popup_region
                    click_x = left + 420
                    click_y = top + 440
                    pyautogui.moveTo(click_x, click_y, duration=0.15)
                    time.sleep(0.1)
                    pyautogui.click()
                    logging.info("✅ Fallback submit click executed")
        else:
            logging.info("ℹ️ No Contact Details popup found, skipping")
        
        time.sleep(2)
        logging.info("✅ Post-booking flow completed")
        logging.info("💰 Please complete the payment manually (UPI/Card)")
        
        self.vision.set_booking_completed(True)
        return True
    
    def reset_state(self):
        self.seats_selected = []
        self.pay_clicked = False
        self.vision.popup_detected = False
        self.vision.seat_positions = {}
        self.vision.booking_completed = False
        self.vision.currently_selected_seat = None
    
    def get_seat_number_from_command(self, command):
        if not command:
            return None
        if command == "11" or command == "eleven":
            return None
        number_map = {
            'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
            'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
            '1': 1, '2': 2, '3': 3, '4': 4, '5': 5,
            '6': 6, '7': 7, '8': 8, '9': 9, '10': 10
        }
        for word, num in number_map.items():
            if word in command.lower():
                return num
        numbers = re.findall(r'\b\d+\b', command)
        if numbers:
            num = int(numbers[0])
            if 1 <= num <= 10:
                return num
        return None
    
    def get_seat_number_from_command_with_keep(self, command):
        if not command:
            return None
        
        command_lower = command.lower()
        keep_keywords = ['keep', 'current', 'same', 'stay', 'continue', 'default', 'existing', 'selected']
        if any(keyword in command_lower for keyword in keep_keywords):
            logging.info("🔍 User wants to keep current seat")
            selected = self.detect_current_seat()
            if selected:
                logging.info(f"✅ Keeping currently selected seat: {selected}")
                return selected
            return None
        
        return self.get_seat_number_from_command(command)


if __name__ == "__main__":
    automation = BookingAutomation()
    print("✅ Booking Automation ready!")