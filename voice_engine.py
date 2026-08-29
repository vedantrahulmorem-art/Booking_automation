# voice_engine.py - UNIFIED VOICE ENGINE FOR ALL MODULES
import os
import sys
import time
import logging
import pyttsx3
import speech_recognition as sr
import sounddevice as sd
import numpy as np
import tempfile
import re

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


class VoiceEngine:
    """
    Unified Voice Engine for all modules.
    """
    
    def __init__(self):
        print("\n🎤 Initializing Voice Engine...")
        
        # TTS
        self.tts = None
        try:
            self.tts = pyttsx3.init()
            self.tts.setProperty('rate', 150)
            self.tts.setProperty('volume', 0.9)
            print("✅ TTS initialized")
        except Exception as e:
            print(f"⚠️ TTS failed: {e}")
        
        # STT
        self.recognizer = sr.Recognizer()
        self.audio_available = False
        self.sample_rate = 16000
        self.device_id = None
        self.max_retries = 3
        
        try:
            devices = sd.query_devices()
            print("\n🎤 Available input devices:")
            for i, device in enumerate(devices):
                if device['max_input_channels'] > 0:
                    print(f"  Device {i}: {device['name']}")
                    if self.device_id is None:
                        self.device_id = i
            
            if self.device_id is not None:
                self.audio_available = True
                print(f"✅ Using audio device: {devices[self.device_id]['name']}")
            else:
                print("❌ No input device found")
        except Exception as e:
            print(f"⚠️ Audio error: {e}")
            self.audio_available = False
        
        print(f"Audio available: {self.audio_available}")
    
    # ==============================================================
    # TTS
    # ==============================================================
    
    def speak(self, text):
        if not text:
            return
        print(f"\n[AI] {text}")
        if self.tts:
            try:
                self.tts.say(text)
                self.tts.runAndWait()
                return True
            except Exception as e:
                print(f"⚠️ TTS error: {e}")
                return False
        return False
    
    # ==============================================================
    # STT - Recording
    # ==============================================================
    
    def record_audio_sounddevice(self, duration=5):
        if not self.audio_available:
            print("⚠️ Audio not available")
            return None
        
        try:
            print("\n🎤 Recording... Speak now!", end="", flush=True)
            recording = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=1,
                dtype=np.int16,
                device=self.device_id
            )
            sd.wait()
            print("\r✅ Recording complete!    ")
            
            audio_data = recording.flatten()
            max_amplitude = np.max(np.abs(audio_data))
            
            if max_amplitude > 10 and max_amplitude < 500:
                gain = 800 / max_amplitude if max_amplitude > 0 else 1
                if gain > 1:
                    audio_data = audio_data * min(gain, 5)
                    print(f"🔊 Applied gain boost: {gain:.1f}x")
            
            if np.max(np.abs(audio_data)) < 30:
                print("⚠️ Audio too quiet or silent")
                return None
            
            print(f"🎵 Audio level: {np.max(np.abs(audio_data))}")
            return audio_data
            
        except Exception as e:
            print(f"\r⚠️ Recording error: {e}")
            return None
    
    # ==============================================================
    # STT - Recognition
    # ==============================================================
    
    def recognize_audio(self, audio_data):
        if audio_data is None:
            return None
        
        try:
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
            temp_file.close()
            
            import soundfile as sf
            sf.write(temp_file.name, audio_data, self.sample_rate)
            
            with sr.AudioFile(temp_file.name) as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.record(source)
            
            try:
                text = self.recognizer.recognize_google(audio)
                print(f"✅ You said: {text}")
                return text.lower()
            except sr.UnknownValueError:
                print("⚠️ Could not understand audio")
                return None
            except sr.RequestError as e:
                print(f"⚠️ Recognition service error: {e}")
                return None
                
        except Exception as e:
            print(f"⚠️ Audio processing error: {e}")
            return None
        finally:
            try:
                os.unlink(temp_file.name)
            except:
                pass
    
    # ==============================================================
    # STT - Main Input Methods
    # ==============================================================
    
    def listen_with_retry(self, timeout=5, retries=3, prompt_retry=True):
        if not self.audio_available:
            print("⚠️ Audio not available")
            return None
        
        for attempt in range(retries):
            if attempt > 0 and prompt_retry:
                if attempt == 1:
                    self.speak("I didn't catch that. Please speak again.")
                elif attempt == 2:
                    self.speak("One more time, please speak clearly.")
                else:
                    self.speak("Last attempt. Please speak clearly.")
            
            audio_data = self.record_audio_sounddevice(timeout)
            if audio_data is None:
                if attempt < retries - 1:
                    print("⏰ No speech detected, trying again...")
                    continue
                else:
                    print("❌ No speech detected after multiple attempts")
                    return None
            
            result = self.recognize_audio(audio_data)
            if result:
                return result
            else:
                if attempt < retries - 1:
                    print("🔄 Recognition failed, retrying...")
                else:
                    print("❌ Recognition failed after multiple attempts")
        
        return None
    
    def get_input(self, prompt=None, timeout=5):
        """Get voice input with fallback to text input."""
        if prompt:
            self.speak(prompt)
        
        if self.audio_available:
            result = self.listen_with_retry(timeout=timeout, retries=self.max_retries, prompt_retry=True)
            if result:
                return result
        
        print("\n⌨️ Please type your response:")
        try:
            return input("> ").strip().lower()
        except:
            return None
    
    # ==============================================================
    # ALIAS METHODS for compatibility with different modules
    # ==============================================================
    
    def listen(self, timeout=5):
        """Alias for get_input() - used by backofFA.py"""
        return self.get_input(timeout=timeout)
    
    def wait_for_input(self, timeout=5):
        """Alias for get_input()"""
        return self.get_input(timeout=timeout)
    
    # ==============================================================
    # HELPER: Date Extraction
    # ==============================================================
    
    def extract_date_from_command(self, command):
        if not command:
            return None
        
        command_lower = command.lower()
        
        months = {
            'january': 1, 'jan': 1,
            'february': 2, 'feb': 2,
            'march': 3, 'mar': 3,
            'april': 4, 'apr': 4,
            'may': 5,
            'june': 6, 'jun': 6,
            'july': 7, 'jul': 7,
            'august': 8, 'aug': 8,
            'september': 9, 'sep': 9,
            'october': 10, 'oct': 10,
            'november': 11, 'nov': 11,
            'december': 12, 'dec': 12
        }
        
        month_found = None
        day_found = None
        
        for month_name, month_num in months.items():
            if month_name in command_lower:
                month_found = month_num
                break
        
        day_pattern = r'\b([1-9]|1[0-9]|2[0-9]|3[0-1])\b'
        day_matches = re.findall(day_pattern, command_lower)
        
        if day_matches:
            day_found = int(day_matches[0])
        
        ordinal_pattern = r'(\d+)(?:st|nd|rd|th)'
        ordinal_matches = re.findall(ordinal_pattern, command_lower)
        if ordinal_matches and not day_found:
            day_found = int(ordinal_matches[0])
        
        if not day_found:
            single_digit = re.findall(r'\b([1-9])\b', command_lower)
            if single_digit:
                day_found = int(single_digit[0])
        
        if day_found and 1 <= day_found <= 31:
            return day_found
        
        return None


if __name__ == "__main__":
    voice = VoiceEngine()
    print("\n✅ Voice Engine ready!")