# 🎬 AI-Powered Movie Booking Assistant

> **A Vision-Based AI Agent that automates approximately 95% of the movie ticket booking workflow using Computer Vision, OCR, Voice Interaction, and Desktop Automation.**

---

## 📌 Overview

Booking movie tickets online often requires repeatedly searching for movies, selecting dates, choosing theatres, handling popups, selecting seats, and navigating multiple screens.

This project introduces an **AI-powered Movie Booking Assistant** that understands voice commands, visually interprets the booking interface, and autonomously performs almost the entire booking process.

Unlike traditional automation bots that depend on fixed coordinates or hardcoded UI elements, this assistant combines **Computer Vision**, **OCR**, **Speech Recognition**, and **Decision-Making Logic** to interact with dynamic interfaces.

Current implementation automates **approximately 95%** of the booking workflow, from launching the booking application to reaching the payment page.

---

# 🚀 Features

### 🎤 Voice Controlled AI

* Natural voice interaction
* Speech Recognition
* Text-to-Speech responses
* Automatic retry if speech is unclear
* Keyboard fallback when voice is unavailable

---

### 👁️ Vision-Based Understanding

The AI continuously observes the screen using Computer Vision.

Instead of blindly clicking predefined locations, it:

* Detects buttons
* Reads on-screen text
* Detects popup windows
* Identifies available booking options
* Makes decisions based on visual information

---

### 📅 Intelligent Date Detection

The assistant dynamically detects

* Available dates
* Current selected date
* Date changes
* Calendar updates

using OCR and image processing.

No predefined coordinates are required.

---

### 🎭 Theatre Selection

The assistant can

* Search for theatres
* Detect theatre names
* Navigate theatre listings
* Continue the booking workflow automatically

---

### 💺 Smart Seat Selection

The AI

* Detects seat layouts
* Understands selected seats
* Allows seat confirmation
* Chooses seats dynamically
* Continues the booking process

---

### 📢 Popup Understanding

Instead of assuming every popup is identical, the assistant recognizes

* Age verification
* Language selection
* Format selection
* Terms & Conditions
* Seat selection dialogs

and decides the appropriate action automatically.

---

### 🗣️ Conversational Experience

The assistant interacts naturally by asking questions such as

> "Would you like to keep the current date?"

> "Would you like to keep the selected seat?"

instead of making assumptions.

---

# 🏗️ System Architecture

```text
                      Voice Command
                            │
                            ▼
                  Speech Recognition
                            │
                            ▼
                   AI Decision Engine
                            │
         ┌──────────────────┼─────────────────┐
         ▼                  ▼                 ▼
 Computer Vision        OCR Engine      Desktop Automation
         │                  │                 │
         └──────────────┬───┘                 │
                        ▼                     │
              Popup Understanding            │
                        │                     │
                        ▼                     ▼
              Booking Workflow Controller
                        │
                        ▼
                 BookMyShow Interface
```

---

# ⚙️ Workflow

## Phase 1

Movie Discovery

* Launch application
* Search movie
* Open movie page
* Click Book Tickets
* Detect popups
* Handle confirmations

---

## Phase 2

Date & Theatre Selection

* Detect available dates
* Detect selected date
* Accept voice commands
* Search theatre
* Select theatre

---

## Phase 3

Seat Booking

* Detect seat layout
* Detect selected seat
* Select preferred seat
* Continue booking
* Reach payment page

---

# 🧠 Technologies Used

* Python
* OpenCV
* Tesseract OCR
* PyAutoGUI
* MSS Screen Capture
* SpeechRecognition
* pyttsx3
* NumPy
* PIL (Pillow)
* Desktop Automation
* Computer Vision
* OCR
* Human-Computer Interaction

---

# 🎯 What Makes This Different?

Most booking bots

❌ Use fixed coordinates

❌ Depend on hardcoded UI elements

❌ Break when layouts change

❌ Cannot understand popups

❌ Cannot interact using voice

---

This project

✅ Uses Computer Vision

✅ Uses OCR

✅ Understands multiple popup types

✅ Supports voice interaction

✅ Detects dates dynamically

✅ Detects seats dynamically

✅ Makes decisions based on screen content

✅ Automates approximately 95% of the booking workflow

---

# 📈 Future Improvements

* Vision-Language Models (VLMs)
* Multi-platform support
* Autonomous UI adaptation
* Reinforcement Learning for UI navigation
* LLM-based planning
* Cross-platform booking support
* Improved seat recommendation
* Cloud deployment

---

# 🎥 Demo

*A demo video/GIF showcasing the complete workflow can be added here.*

---

# 💡 Learning Outcomes

This project helped me gain practical experience in

* AI Agents
* Computer Vision
* OCR
* Desktop Automation
* Human-Computer Interaction
* Voice Interfaces
* Intelligent Decision Making
* System Design

---

# 🤝 Contributions

Contributions, suggestions, and feedback are welcome.

If you're interested in AI Agents, Computer Vision, Automation Engineering, or Intelligent User Interfaces, feel free to connect or contribute.

---

# 📬 Contact

**Vedant Rahul More**

📧 Email: *[your-email@example.com](mailto:your-email@example.com)*

💼 LinkedIn: *your-linkedin-profile*

🐙 GitHub: *your-github-profile*

---

⭐ If you found this project interesting, consider giving it a star!
