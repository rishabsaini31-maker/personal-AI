import logging
import time
from voice_input.voice_input import VoiceInputHandler
from nlp.nlp_processor import NaturalLanguageProcessor
from task_executor.task_executor import TaskExecutor
from response_generator.response_generator import ResponseGenerator
from tts.text_to_speech import TextToSpeech

class JarvisAssistant:
    """
    Main Jarvis AI Assistant class that integrates all modules for voice-activated interaction.
    """

    def __init__(self, wake_word="Jarvis"):
        """
        Initialize the Jarvis Assistant with all required modules.

        :param wake_word: The wake word to activate the assistant (default: "Jarvis")
        """
        self.wake_word = wake_word
        self.running = False

        # Set up logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)

        # Initialize modules
        try:
            self.logger.info("Initializing Voice Input Handler...")
            self.voice_handler = VoiceInputHandler(wake_word=self.wake_word)

            self.logger.info("Initializing Natural Language Processor...")
            self.nlp_processor = NaturalLanguageProcessor()

            self.logger.info("Initializing Task Executor...")
            self.task_executor = TaskExecutor()

            self.logger.info("Initializing Response Generator...")
            self.response_generator = ResponseGenerator()

            self.logger.info("Initializing Text-to-Speech...")
            self.tts = TextToSpeech()

            self.logger.info("Jarvis Assistant initialized successfully")

        except Exception as e:
            self.logger.error(f"Failed to initialize Jarvis Assistant: {e}")
            raise

    def start(self):
        """
        Start the main interaction loop of the assistant.
        Continuously listens for wake word, processes commands, and responds.
        """
        self.running = True
        self.logger.info(f"Jarvis Assistant started. Listening for wake word: '{self.wake_word}'")

        try:
            while self.running:
                # Listen for wake word
                self.logger.info("Waiting for wake word...")
                wake_detected = self.voice_handler.listen_for_wake_word(timeout=30)  # 30 second timeout

                if not self.running:
                    break

                if wake_detected:
                    self.logger.info("Wake word detected. Listening for command...")

                    # Capture speech input
                    speech_input = self.voice_handler.get_speech_input(timeout=10)

                    if speech_input:
                        self.logger.info(f"Processing input: '{speech_input}'")

                        try:
                            # Process through NLP
                            nlp_result = self.nlp_processor.process_text(speech_input)
                            self.logger.info(f"NLP Result: intent={nlp_result.get('intent')}, confidence={nlp_result.get('confidence')}")

                            # Execute task
                            task_result = self.task_executor.execute_task(nlp_result)
                            self.logger.info(f"Task Result: status={task_result.get('status')}")

                            # Generate response
                            response = self.response_generator.generate_response(task_result, nlp_result)
                            self.logger.info(f"Generated response: '{response}'")

                            # Speak response
                            self.tts.speak(response)

                        except Exception as e:
                            error_msg = f"Sorry, I encountered an error processing your request: {str(e)}"
                            self.logger.error(f"Error in processing loop: {e}")
                            self.tts.speak(error_msg)
                    else:
                        self.logger.warning("No speech input captured")
                        self.tts.speak("I didn't catch that. Could you please repeat?")
                else:
                    self.logger.debug("Wake word timeout, continuing to listen...")

        except KeyboardInterrupt:
            self.logger.info("Received keyboard interrupt, stopping assistant...")
        except Exception as e:
            self.logger.error(f"Unexpected error in main loop: {e}")
        finally:
            self.stop()

    def stop(self):
        """
        Stop the assistant and clean up resources.
        """
        self.logger.info("Stopping Jarvis Assistant...")
        self.running = False

        try:
            self.tts.stop()
            self.logger.info("Text-to-Speech stopped")
        except Exception as e:
            self.logger.error(f"Error stopping TTS: {e}")

        self.logger.info("Jarvis Assistant stopped")