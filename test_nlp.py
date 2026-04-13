#!/usr/bin/env python3
"""
Simple test script for NLP processor.
"""

from nlp.nlp_processor import NaturalLanguageProcessor

def test_nlp():
    processor = NaturalLanguageProcessor()

    test_inputs = [
        "What time is it?",
        "Open Chrome",
        "Search for Python tutorials",
        "Turn up the volume",
        "Play music",
        "What's the weather like?",
        "Remind me to call mom at 5pm",
        "Hello Jarvis"
    ]

    for text in test_inputs:
        print(f"\nTesting: '{text}'")
        result = processor.process_text(text)
        print(f"Intent: {result['intent']}")
        print(f"Entities: {result['entities']}")
        print(f"Confidence: {result['confidence']}")
        print(f"Sentiment: {result['sentiment']}")
        print(f"Urgency: {result['urgency']}")

if __name__ == "__main__":
    test_nlp()