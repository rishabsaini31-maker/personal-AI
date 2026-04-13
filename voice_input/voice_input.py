import speech_recognition as sr
import time
import logging

class VoiceInputHandler:
    def __init__(self, wake_word="Jarvis", microphone_index=None, energy_threshold=300, wake_word_sensitivity=0.8):
        """
        Initialize the VoiceInputHandler.

        :param wake_word: The wake word to listen for (default: "Jarvis")
        :param microphone_index: Index of the microphone to use (default: None, uses default)
        :param energy_threshold: Energy threshold for speech detection (default: 300)
        :param wake_word_sensitivity: Sensitivity for wake word matching (0.0 to 1.0, default: 0.8)
        """
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)

        self.wake_word = wake_word.lower()
        self.microphone_index = microphone_index
        self.energy_threshold = energy_threshold
        self.wake_word_sensitivity = wake_word_sensitivity

        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = self.energy_threshold

        try:
            self.microphone = sr.Microphone(device_index=self.microphone_index)
            # Adjust for ambient noise
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
        except Exception as e:
            self.logger.error(f"Failed to initialize microphone: {e}")
            raise

    def listen_for_wake_word(self, timeout=10):
        """
        Listen continuously for the wake word.

        :param timeout: Timeout for listening (default: 10 seconds)
        :return: True if wake word detected, False otherwise
        """
        self.logger.info(f"Listening for wake word: '{self.wake_word}'")
        start_time = time.time()
        with self.microphone as source:
            while time.time() - start_time < timeout:
                try:
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=3)
                    text = self.recognizer.recognize_google(audio).lower()
                    if self.wake_word in text:
                        self.logger.info("Wake word detected")
                        return True
                except sr.WaitTimeoutError:
                    continue  # Continue listening
                except sr.UnknownValueError:
                    continue  # Could not understand, try again
                except sr.RequestError as e:
                    self.logger.error(f"Speech recognition request failed: {e}")
                    return False
            self.logger.warning("Timeout while listening for wake word")
            return False

    def get_speech_input(self, timeout=5):
        """
        Capture and transcribe speech input to text.

        :param timeout: Timeout for listening (default: 5 seconds)
        :return: Transcribed text or None if failed
        """
        self.logger.info("Listening for speech input")
        with self.microphone as source:
            try:
                audio = self.recognizer.listen(source, timeout=timeout)
                text = self.recognizer.recognize_google(audio)
                self.logger.info(f"Transcribed: '{text}'")
                return text
            except sr.WaitTimeoutError:
                self.logger.warning("Timeout while listening for speech input")
                return None
            except sr.UnknownValueError:
                self.logger.warning("Could not understand audio")
                return None
            except sr.RequestError as e:
                self.logger.error(f"Speech recognition request failed: {e}")
                return None