#!/usr/bin/env python3
"""
Main entry point for the Jarvis AI Assistant.
Initializes and runs the JarvisAssistant.
"""

import sys
import logging
from jarvis_assistant import JarvisAssistant

def main():
    """Main function to run the Jarvis AI Assistant."""
    # Set up basic logging for the main script
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )

    try:
        # Initialize the assistant
        assistant = JarvisAssistant(wake_word="Jarvis")

        # Start the assistant (this will run the main loop)
        assistant.start()

    except KeyboardInterrupt:
        logging.info("Assistant interrupted by user")
    except Exception as e:
        logging.error(f"Failed to run assistant: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
    