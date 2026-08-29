# app.py - UNIFIED COMPLETE MOVIE BOOKING APPLICATION
import sys
import time
import logging
import warnings
warnings.filterwarnings("ignore")

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

try:
    from voice_engine import VoiceEngine
    from backofFA import BookingAutomation as FirstAutomation
    from backofSA import SBookingAutomation as SecondAutomation
    from backofTA import BookingAutomation as ThirdAutomation
    print("✅ All modules imported successfully!")
except ImportError as e:
    print(f"❌ Import error: {e}")
    sys.exit(1)


class UnifiedMovieBookingApp:
    def __init__(self):
        print("\n" + "="*70)
        print("🎬 UNIFIED AI MOVIE BOOKING ASSISTANT")
        print("="*70)
        print("Phase 1: Search & Open Movie (backofFA.py)")
        print("Phase 2: Date Selection & Theater Search (backofSA.py)")
        print("Phase 3: Seat Selection & Booking (backofTA.py)")
        print("Press Ctrl+C to stop at any time.")
        print("="*70 + "\n")
        
        logging.info("Starting Unified Movie Booking App...")
        
        self.voice = VoiceEngine()
        self.first_automation = FirstAutomation()
        self.second_automation = SecondAutomation()
        self.third_automation = ThirdAutomation()
        
        self.is_running = True
        self.movie_name = None
        self.selected_date = None
        self.selected_theater = None
        self.selected_seat = None
        self.date_selected = False
        self.theater_searched = False
        
        # User contact details for booking
        self.user_email = None
        self.user_phone = None
        
        self.run()
    
    def speak(self, text):
        self.voice.speak(text)
    
    def listen(self, timeout=5):
        return self.voice.get_input(timeout=timeout)
    
    def confirm_with_user(self, message, timeout=4):
        self.speak(message)
        self.speak("Say yes to continue, or no to stop.")
        response = self.listen(timeout)
        if response and ('no' in response.lower() or 'stop' in response.lower()):
            return False
        return True
    
    # ==============================================================
    # PHASE 1: SEARCH & OPEN MOVIE (USES backofFA.py)
    # ==============================================================
    
    def phase1_search_movie(self):
        print("\n" + "-"*50)
        print("📌 PHASE 1: Searching and Opening Movie")
        print("-"*50)
        
        self.speak("Phase 1: Let me search and open the movie for you.")
        
        # Step 1: Open WebCatalog
        self.speak("Opening WebCatalog...")
        if not self.first_automation.open_webcatalog_and_click_bookmyshow(self.voice):
            self.speak("Could not open WebCatalog automatically.")
            self.speak("Please open WebCatalog and BookMyShow manually.")
            input("Press Enter after opening WebCatalog and BookMyShow...")
        
        # Step 2: Get movie name
        for attempt in range(3):
            self.speak("Which movie would you like to book tickets for?")
            self.movie_name = self.listen(timeout=6)
            
            if self.movie_name:
                break
            else:
                if attempt < 2:
                    self.speak("I didn't hear you. Please say the movie name.")
                else:
                    self.speak("Please type the movie name.")
                    self.movie_name = input("\n🎬 Enter movie name: ").strip()
                    break
        
        if not self.movie_name:
            self.speak("No movie name provided. Cannot proceed.")
            return False
        
        self.speak(f"Searching for {self.movie_name}...")
        
        # Step 3: Search for movie
        if not self.first_automation.ultra_fast_paste_and_search(self.movie_name, self.voice):
            self.speak("Failed to search for the movie. Please search manually.")
            input("Press Enter after searching for the movie...")
        
        # Step 4: Click first movie result
        self.speak("Opening the first movie result...")
        if not self.first_automation.click_first_movie_result(self.voice):
            self.speak("Failed to open the movie. Please click it manually.")
            input("Press Enter after clicking the movie...")
        
        # Step 5: Click Book Tickets button
        self.speak("Clicking the Book Tickets button...")
        if not self.first_automation.click_book_tickets_button_dynamic(self.voice):
            self.speak("Failed to click Book Tickets. Please click it manually.")
            input("Press Enter after clicking Book Tickets...")
        
        # Step 6: Handle popups
        self.speak("Checking for popups...")
        self.first_automation.detect_dark_overlay_and_popup(self.voice)
        
        self.speak("Phase 1 complete! Movie is open and ready.")
        
        return self.confirm_with_user("Would you like to proceed to date and theater selection?")
    
    # ==============================================================
    # PHASE 2: DATE & THEATER SELECTION (USES backofSA.py)
    # ==============================================================
    
    def phase2_date_theater(self):
        print("\n" + "-"*50)
        print("📌 PHASE 2: Date Selection and Theater Search")
        print("-"*50)
        
        self.speak("Phase 2: Would you like to select a date or search for a theater? Say date or theater.")
        
        # Ask user what they want to do first
        action = self.listen(timeout=5)
        
        # Check if user said "theater" or "theatre"
        if action and ('theater' in action.lower() or 'theatre' in action.lower()):
            # User wants THEATER first
            self.speak("Let's search for a theater.")
            self.handle_theater_search()
            # After theater search, ask if they want to select a date
            if self.confirm_with_user("Would you like to select a date now?"):
                self.handle_date_selection()
        else:
            # User wants DATE first (default)
            self.handle_date_selection()
            # After date selection, auto-proceed to theater search
            self.speak("Now let's search for a theater.")
            self.handle_theater_search()
        
        return True
    
    def handle_date_selection(self):
        """Handle date selection using backofSA.py"""
        self.second_automation.keep_current_date = False
        
        self.speak("Finding available dates...")
        dates = self.second_automation.get_available_dates()
        
        if not dates:
            self.speak("No available dates found. Please check manually.")
            input("Press Enter after selecting a date manually...")
            return
        
        date_text = self.second_automation.speak_available_dates()
        self.speak(date_text)
        
        selected_date = None
        for attempt in range(3):
            self.speak("Which date would you like to select? Say the date number, or say 'current' to keep the current date.")
            response = self.listen(timeout=5)
            
            if response:
                if 'current' in response.lower() or 'keep' in response.lower() or 'same' in response.lower():
                    default_date = self.second_automation.get_default_date()
                    if default_date and default_date in dates:
                        selected_date = default_date
                        self.speak(f"Keeping the current date: {default_date}.")
                        self.second_automation.keep_current_date = True
                        break
                    else:
                        self.speak("No current date found. Please select a date number.")
                        continue
                
                date_num = self.second_automation.get_date_from_command(response)
                if date_num and date_num in dates:
                    selected_date = date_num
                    self.speak(f"Selected date: {date_num}.")
                    self.second_automation.keep_current_date = False
                    break
                else:
                    self.speak(f"Date '{response}' is not available. Available dates: {', '.join(map(str, dates))}")
            else:
                if attempt < 2:
                    self.speak("I didn't hear you. Please say the date number.")
                else:
                    self.speak("Please type the date number.")
                    date_input = input("\n📅 Enter date number: ").strip()
                    if date_input.isdigit():
                        date_num = int(date_input)
                        if date_num in dates:
                            selected_date = date_num
                            self.speak(f"Selected date: {date_num}.")
                            self.second_automation.keep_current_date = False
                            break
        
        if not selected_date:
            selected_date = dates[0]
            self.speak(f"Using first available date: {selected_date}.")
            self.second_automation.keep_current_date = False
        
        self.selected_date = selected_date
        
        if self.selected_date:
            if self.second_automation.keep_current_date:
                self.speak(f"Keeping the current date: {self.selected_date}. No click needed.")
                self.date_selected = True
            else:
                if self.second_automation.select_date(self.selected_date):
                    self.speak(f"Date {self.selected_date} selected successfully.")
                    self.date_selected = True
                else:
                    self.speak(f"Failed to select date {self.selected_date}. Please click it manually.")
                    input("Press Enter after selecting the date...")
                    self.date_selected = True
        
        self.second_automation.keep_current_date = False
    
    def handle_theater_search(self):
        """Handle theater search using backofSA.py"""
        self.speak("Which theater would you like to search for?")
        theater_name = self.listen(timeout=6)
        
        if not theater_name:
            self.speak("I didn't hear the theater name. Please type it.")
            theater_name = input("\n🎭 Enter theater name: ").strip()
        
        if theater_name:
            self.speak(f"Searching for {theater_name}...")
            
            if self.second_automation.search_theater(theater_name):
                self.selected_theater = theater_name
                self.theater_searched = True
                self.speak(f"Search completed for {theater_name}.")
                self.speak("You can scroll using your mouse or trackpad to see all theaters.")
                self.speak("Click on any showtime you want to select manually.")
            else:
                self.speak(f"Could not search for {theater_name}.")
                self.speak("Please click the magnifying glass and search manually.")
                input("Press Enter after searching for the theater...")
                self.theater_searched = True
        else:
            self.speak("No theater name provided.")
            self.speak("Please search for a theater manually.")
            input("Press Enter after searching for the theater...")
            self.theater_searched = True
    
    # ==============================================================
    # PHASE 3: SEAT SELECTION (USES backofTA.py)
    # ==============================================================
    
    # app.py - Updated Phase 3 method (replace the existing one)

    def phase3_seat_selection(self):
        """Phase 3: Seat Selection and Booking using backofTA.py"""
        print("\n" + "-"*50)
        print("📌 PHASE 3: Seat Selection and Booking")
        print("-"*50)
        
        self.speak("Phase 3: Let me help you select seats.")
        
        # Step 1: Detect seat selection popup
        self.speak("Checking for seat selection popup...")
        time.sleep(2)
        
        if not self.third_automation.is_popup_visible():
            self.speak("Seat selection popup not detected.")
            self.speak("Please click on a showtime first to open the seat selection popup.")
            input("Press Enter after the seat selection popup appears...")
            
            if not self.third_automation.is_popup_visible():
                self.speak("Still no popup detected. Please open it manually.")
                input("Press Enter after the seat selection popup appears...")
                if not self.third_automation.is_popup_visible():
                    self.speak("Cannot proceed without seat selection popup.")
                    return False
        
        # Step 2: Check if there's already a selected seat (red circle with white text)
        current_seat = self.third_automation.detect_current_seat()
        
        # Step 3: Get seat number from user (with "keep current" support)
        if current_seat:
            self.speak(f"Seat {current_seat} is currently selected.")
            self.speak("Say 'keep' to keep this seat, or say a number to select a different seat.")
        
        seat_num = self.get_seat_number_with_keep(current_seat)
        
        # Step 4: Click the selected seat (if different from current)
        if seat_num is None:
            self.speak("No seat selected. Please select a seat manually.")
            input("Press Enter after selecting a seat...")
            seat_num = self.third_automation.detect_current_seat()
            if seat_num is None:
                self.speak("Still no seat detected. Using seat 1.")
                seat_num = 1
        
        if current_seat is not None and seat_num == current_seat:
            self.speak(f"Keeping seat {seat_num}.")
            self.selected_seat = seat_num
        else:
            if self.third_automation.click_seat(seat_num):
                self.speak(f"Clicked seat {seat_num}.")
                self.selected_seat = seat_num
            else:
                self.speak(f"Could not select seat {seat_num}. Please click manually.")
                input("Press Enter after selecting the seat manually...")
        
        # Step 5: Click Select Seats button
        self.speak("Clicking the Select Seats button...")
        if self.third_automation.click_select_button():
            self.speak("Seats selected!")
        else:
            self.speak("Could not click Select Seats. Please click it manually.")
            input("Press Enter after clicking Select Seats...")
        
        # Step 6: LOOK FOR PAY RECTANGLE IMMEDIATELY
        self.speak("Looking for payment option...")
        time.sleep(2)
        
        pay_clicked = False
        for attempt in range(5):
            if self.third_automation.detect_pay_rectangle():
                self.speak("Pay option found. Clicking it...")
                if self.third_automation.click_pay_rectangle():
                    pay_clicked = True
                    self.speak("Pay option clicked. Processing booking flow...")
                    break
            time.sleep(1)
        
        if not pay_clicked:
            self.speak("Pay option not found. Please click the Pay button manually.")
            input("Press Enter after clicking Pay...")
            self.third_automation.pay_rectangle_clicked = True
        
        # Step 7: Now get contact details
        if not self.user_email:
            self.user_email = self.get_email_from_user()
        if not self.user_phone:
            self.user_phone = self.get_phone_from_user()
        
        # Step 8: Complete post-booking flow
        self.speak("Processing booking details...")
        if self.third_automation.complete_post_booking_flow(self.user_email, self.user_phone):
            self.speak("Booking flow completed!")
        else:
            self.speak("Some steps were skipped. Please complete manually if needed.")
        
        # Step 9: Wait for payment
        self.wait_for_payment()
        
        self.speak("Phase 3 complete! Booking process finished.")
        return True

    def get_seat_number_with_keep(self, current_seat=None):
        """Get seat number from user with support for keeping current seat"""
        for attempt in range(3):
            if attempt == 0:
                if current_seat:
                    self.speak(f"Which seat number would you like to select? Say a number from 1 to 10, or say 'keep' to keep seat {current_seat}.")
                else:
                    self.speak("Which seat number would you like to select? Say a number from 1 to 10.")
            else:
                if current_seat:
                    self.speak(f"Please say a number from 1 to 10, or say 'keep' for seat {current_seat}. Attempt {attempt + 1} of 3.")
                else:
                    self.speak(f"Please say a number from 1 to 10. Attempt {attempt + 1} of 3.")
            
            response = self.listen(timeout=5)
            if response:
                # Check if user wants to keep current seat
                if 'keep' in response.lower() or 'current' in response.lower() or 'same' in response.lower():
                    if current_seat:
                        self.speak(f"Keeping seat {current_seat}.")
                        return current_seat
                    else:
                        self.speak("No current seat detected. Please say a seat number.")
                        continue
                
                # Try to get seat number using the updated method
                num = self.third_automation.get_seat_number_from_command_with_keep(response)
                if num and 1 <= num <= 10:
                    self.speak(f"Selecting seat {num}.")
                    return num
                else:
                    self.speak(f"Please say a number from 1 to 10. I heard '{response}'.")
            else:
                if attempt < 2:
                    self.speak("I didn't hear you. Please speak again.")
        
        self.speak("I'm having trouble hearing you. Please type the seat number.")
        try:
            typed = input("\n⌨️ Enter seat number (1-10), or 'keep' for current seat: ").strip()
            if typed.lower() in ['keep', 'current', 'same']:
                if current_seat:
                    return current_seat
                else:
                    self.speak("No current seat detected. Please enter a number.")
                    typed = input("\n⌨️ Enter seat number (1-10): ").strip()
            num = int(typed)
            if 1 <= num <= 10:
                return num
        except:
            pass
        
        if current_seat:
            self.speak(f"Using currently selected seat {current_seat}.")
            return current_seat
        
        self.speak("Using seat number 1.")
        return 1
    
    def get_email_from_user(self):
        """Get email from user"""
        self.speak("Please provide your email address for the booking.")
        self.speak("What is your email address?")
        
        email = None
        for attempt in range(3):
            response = self.listen(timeout=6)
            if response:
                email_clean = response.lower().strip()
                email_clean = email_clean.replace(' at the rate ', '@')
                email_clean = email_clean.replace(' at the rate', '@')
                email_clean = email_clean.replace(' at ', '@')
                email_clean = email_clean.replace(' at', '@')
                email_clean = email_clean.replace(' dot ', '.')
                email_clean = email_clean.replace(' dot', '.')
                email_clean = email_clean.replace(' point ', '.')
                email_clean = email_clean.replace(' ', '')
                
                if '@' in email_clean and '.' in email_clean:
                    email = email_clean
                    self.speak(f"Email: {email}")
                    return email
                else:
                    self.speak(f"I heard '{response}'. Please say your email clearly.")
            else:
                if attempt < 2:
                    self.speak("I didn't hear you. Please speak again.")
        
        if not email:
            self.speak("Please type your email address.")
            email = input("\n⌨️ Enter your email: ").strip()
            email = email.lower().replace(' ', '')
        
        return email
    
    def get_phone_from_user(self):
        """Get phone number from user"""
        self.speak("What is your phone number?")
        
        phone = None
        for attempt in range(3):
            response = self.listen(timeout=6)
            if response:
                clean_phone = ''.join(filter(str.isdigit, response))
                if len(clean_phone) == 10:
                    phone = clean_phone
                    self.speak(f"Phone number: {phone}")
                    return phone
                else:
                    self.speak("Please say a 10-digit phone number.")
            else:
                if attempt < 2:
                    self.speak("I didn't hear you. Please speak again.")
        
        if not phone:
            self.speak("Please type your 10-digit phone number.")
            phone = input("\n⌨️ Enter your phone number: ").strip()
            phone = ''.join(filter(str.isdigit, phone))
        
        return phone
    
    def wait_for_payment(self):
        """Wait for user to complete payment manually"""
        logging.info("💰 Waiting for payment completion...")
        self.speak("Please complete the payment manually using UPI or Card.")
        self.speak("After payment is complete, say 'done' or 'complete'.")
        
        while self.is_running:
            response = self.listen(timeout=30)
            if response and ('done' in response.lower() or 'complete' in response.lower() or 'yes' in response.lower()):
                self.speak("Payment completed! Booking confirmed!")
                return True
            else:
                self.speak("Still waiting for payment. Say 'done' when complete.")
        
        return False
    
    # ==============================================================
    # MAIN EXECUTION
    # ==============================================================
    
    def run(self):
        try:
            self.speak("Hello! I'm your unified AI movie booking assistant.")
            time.sleep(0.5)
            
            # Phase 1
            if not self.phase1_search_movie():
                self.speak("Phase 1 stopped. Exiting.")
                return
            
            # Phase 2
            self.phase2_date_theater()
            
            # Ask if user wants to proceed to seat selection
            if not self.confirm_with_user("Would you like to proceed to seat selection?"):
                self.speak("Exiting. Goodbye!")
                return
            
            # Phase 3
            self.speak("Proceeding to Phase 3: Seat Selection.")
            self.phase3_seat_selection()
            
            # Summary
            self.speak("All phases complete! Enjoy your movie!")
            print("\n" + "="*70)
            print("🎬 BOOKING COMPLETE!")
            print("="*70)
            print(f"Movie: {self.movie_name}")
            print(f"Date: {self.selected_date}")
            print(f"Theater: {self.selected_theater}")
            print(f"Seats: {self.selected_seat}")
            print("="*70 + "\n")
            
        except KeyboardInterrupt:
            print("\n\n👋 Interrupted by user. Goodbye!")
            self.speak("Goodbye!")
        except Exception as e:
            logging.error(f"Application error: {e}")
            print(f"\n❌ Error: {e}")
            print("Please try running the application again.")
        finally:
            self.cleanup()
    
    def cleanup(self):
        try:
            self.first_automation.reset_state()
            self.second_automation.reset_state()
            self.third_automation.reset_state()
            print("\n✅ Cleanup complete.")
        except:
            pass


def main():
    try:
        app = UnifiedMovieBookingApp()
    except Exception as e:
        print(f"❌ Failed to start application: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()