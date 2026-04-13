import queue
import threading
import logging
import subprocess
import platform

try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    PYTTSX3_AVAILABLE = False
    logging.warning("pyttsx3 not available, using system TTS")

class TextToSpeech:
    """
    Text-to-Speech class using pyttsx3 if available, otherwise system TTS.
    Supports queuing, asynchronous playback, and configuration options.
    """

    def __init__(self):
        """
        Initialize the TTS engine with default settings.
        """
        self.use_system_tts = not PYTTSX3_AVAILABLE
        if self.use_system_tts:
            self.speech_queue = queue.Queue()
            self.worker_thread = threading.Thread(target=self._system_worker, daemon=True)
            self.worker_thread.start()
        else:
            try:
                self.engine = pyttsx3.init()
                self.speech_queue = queue.Queue()
                self.worker_thread = threading.Thread(target=self._worker, daemon=True)
                self.worker_thread.start()
                # Set default properties
                self.set_rate(200)  # Default rate: 200 words per minute
                self.set_volume(0.8)  # Default volume: 80%
                self.set_voice()  # Default voice
            except Exception as e:
                logging.error(f"Failed to initialize TTS engine: {e}")
                raise

    def speak(self, text):
        """
        Add text to the speech queue for asynchronous playback.

        Args:
            text (str): The text to be spoken.
        """
        if not isinstance(text, str) or not text.strip():
            logging.warning("Invalid text provided to speak method.")
            return
        self.speech_queue.put(text)

    def _worker(self):
        """
        Worker thread that processes the speech queue using pyttsx3.
        """
        while True:
            try:
                text = self.speech_queue.get()
                self.engine.say(text)
                self.engine.runAndWait()
                self.speech_queue.task_done()
            except Exception as e:
                logging.error(f"TTS playback error: {e}")
                # Continue processing other items in the queue

    def _system_worker(self):
        """
        Worker thread that processes the speech queue using system TTS.
        """
        while True:
            try:
                text = self.speech_queue.get()
                if platform.system() == 'Darwin':  # macOS
                    subprocess.call(['say', text])
                elif platform.system() == 'Linux':
                    subprocess.call(['espeak', text])
                else:
                    logging.warning("System TTS not supported on this platform")
                self.speech_queue.task_done()
            except Exception as e:
                logging.error(f"System TTS playback error: {e}")
                # Continue processing other items in the queue

    def set_voice(self, voice_id=None):
        """
        Set the voice for speech synthesis.

        Args:
            voice_id (str, optional): Specific voice ID to use. If None, uses the first available voice.
        """
        if self.use_system_tts:
            logging.info("Voice setting not supported with system TTS.")
            return
        try:
            voices = self.engine.getProperty('voices')
            if not voices:
                logging.warning("No voices available.")
                return
            if voice_id is None:
                self.engine.setProperty('voice', voices[0].id)
            else:
                for voice in voices:
                    if voice_id.lower() in voice.id.lower():
                        self.engine.setProperty('voice', voice.id)
                        return
                logging.warning(f"Voice '{voice_id}' not found. Using default voice.")
                self.engine.setProperty('voice', voices[0].id)
        except Exception as e:
            logging.error(f"Failed to set voice: {e}")

    def set_rate(self, rate):
        """
        Set the speech rate (words per minute).

        Args:
            rate (int): Speech rate between 100-300 WPM.
        """
        if self.use_system_tts:
            logging.info("Rate setting not supported with system TTS.")
            return
        try:
            rate = max(100, min(300, rate))  # Clamp to reasonable range
            self.engine.setProperty('rate', rate)
        except Exception as e:
            logging.error(f"Failed to set speech rate: {e}")

    def set_volume(self, volume):
        """
        Set the speech volume.

        Args:
            volume (float): Volume level between 0.0 and 1.0.
        """
        if self.use_system_tts:
            logging.info("Volume setting not supported with system TTS.")
            return
        try:
            volume = max(0.0, min(1.0, volume))  # Clamp to 0.0-1.0
            self.engine.setProperty('volume', volume)
        except Exception as e:
            logging.error(f"Failed to set volume: {e}")

    def stop(self):
        """
        Stop the TTS engine and worker thread.
        """
        try:
            if not self.use_system_tts:
                self.engine.stop()
            self.worker_thread.join(timeout=1.0)
        except Exception as e:
            logging.error(f"Error stopping TTS: {e}")