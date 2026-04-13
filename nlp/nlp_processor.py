import spacy
# from spacytextblob.spacytextblob import SpacyTextBlob  # Commented out for compatibility
import logging

class NaturalLanguageProcessor:
    """
    Natural Language Processing module for Jarvis AI Assistant.
    Handles text analysis, intent classification, entity extraction.
    """

    def __init__(self):
        """Initialize the NLP processor with spaCy model."""
        try:
            self.nlp = spacy.load("en_core_web_sm")
            # self.nlp.add_pipe("spacytextblob")  # Commented out for compatibility
        except OSError:
            raise OSError("spaCy model 'en_core_web_sm' not found. Please install it with: python -m spacy download en_core_web_sm")

        # Context awareness: store previous intents
        self.context_history = []

    def process_text(self, text):
        """
        Process input text and return structured analysis.

        Args:
            text (str): Input text to analyze

        Returns:
            dict: Structured data containing:
                - intent: Classified intent (str)
                - entities: List of extracted entities (list of dicts)
                - confidence: Confidence score (float)
                - sentiment: Sentiment polarity (-1 to 1) (float) - currently disabled
                - urgency: Urgency level based on keywords (str)
        """
        if not text or not isinstance(text, str):
            logging.warning("Invalid text input for NLP processing")
            return {
                'intent': 'unknown',
                'entities': [],
                'confidence': 0.0,
                'sentiment': 0.0,
                'urgency': 'low'
            }

        logging.info(f"Processing text: '{text}'")

        # Process text with spaCy
        doc = self.nlp(text)

        # Classify intent
        intent = self._classify_intent(text, doc)
        logging.info(f"Classified intent: {intent}")

        # Extract entities
        entities = self._extract_entities(doc, text)
        logging.info(f"Extracted entities: {entities}")

        # Calculate confidence
        confidence = self._calculate_confidence(intent, entities, doc)
        logging.info(f"Confidence score: {confidence}")

        # Get sentiment (disabled for compatibility)
        sentiment = 0.0
        logging.info(f"Sentiment: {sentiment}")

        # Determine urgency
        urgency = self._determine_urgency(text, sentiment)
        logging.info(f"Urgency: {urgency}")

        # Update context
        self._update_context(intent)

        return {
            'intent': intent,
            'entities': entities,
            'confidence': confidence,
            'sentiment': sentiment,
            'urgency': urgency
        }

    def _classify_intent(self, text, doc):
        """
        Classify the intent of the input text using rule-based approach.

        Args:
            text (str): Original text
            doc: spaCy Doc object

        Returns:
            str: Classified intent
        """
        text_lower = text.lower()

        # Common assistant commands
        if any(word in text_lower for word in ['open', 'launch', 'start']) and \
           any(word in text_lower for word in ['app', 'application', 'program']):
            return 'open_app'

        if any(word in text_lower for word in ['search', 'find', 'look up', 'google']):
            return 'search_web'

        if any(word in text_lower for word in ['turn', 'switch', 'control', 'set']) and \
           any(word in text_lower for word in ['light', 'lights', 'device', 'tv', 'music', 'volume']):
            return 'control_device'

        if any(word in text_lower for word in ['play', 'pause', 'stop', 'next', 'previous']) and \
           any(word in text_lower for word in ['music', 'song', 'video', 'media']):
            return 'media_control'

        if any(word in text_lower for word in ['remind', 'reminder', 'schedule', 'set timer']):
            return 'schedule_task'

        if any(word in text_lower for word in ['weather', 'temperature', 'forecast']):
            return 'get_weather'

        if any(word in text_lower for word in ['time', 'date', 'what time']):
            return 'get_time'

        if any(word in text_lower for word in ['call', 'dial', 'phone']):
            return 'make_call'

        if any(word in text_lower for word in ['message', 'text', 'send']):
            return 'send_message'

        # Check context for follow-up intents
        if self.context_history and self.context_history[-1] in ['search_web', 'open_app']:
            if len(text.split()) < 5:  # Short response, likely a follow-up
                return self.context_history[-1]

        return 'unknown'

    def _extract_entities(self, doc, text):
        """
        Extract entities from the text using spaCy NER and custom patterns.

        Args:
            doc: spaCy Doc object
            text (str): Original text

        Returns:
            list: List of entity dictionaries with 'text' and 'label'
        """
        entities = []

        # Standard spaCy NER
        for ent in doc.ents:
            entities.append({
                'text': ent.text,
                'label': ent.label_
            })

        # Custom entity extraction for assistant-specific entities
        text_lower = text.lower()

        # Extract app names (words after "open" or "launch")
        if 'open' in text_lower or 'launch' in text_lower:
            words = text.split()
            for i, word in enumerate(words):
                if word.lower() in ['open', 'launch'] and i + 1 < len(words):
                    app_name = words[i + 1]
                    if app_name not in [e['text'] for e in entities]:
                        entities.append({
                            'text': app_name,
                            'label': 'APP'
                        })

        # Extract search terms
        if 'search' in text_lower or 'find' in text_lower:
            # Simple extraction: everything after search keywords
            search_keywords = ['search', 'find', 'look up', 'google']
            for keyword in search_keywords:
                if keyword in text_lower:
                    idx = text_lower.find(keyword) + len(keyword)
                    query = text[idx:].strip()
                    if query and query not in [e['text'] for e in entities]:
                        entities.append({
                            'text': query,
                            'label': 'SEARCH_QUERY'
                        })
                    break

        return entities

    def _calculate_confidence(self, intent, entities, doc):
        """
        Calculate confidence score based on intent classification and entity extraction.

        Args:
            intent (str): Classified intent
            entities (list): Extracted entities
            doc: spaCy Doc object

        Returns:
            float: Confidence score between 0 and 1
        """
        confidence = 0.0

        # Base confidence from intent classification
        if intent != 'unknown':
            confidence += 0.6

        # Boost confidence if entities found
        if entities:
            confidence += 0.2

        # Boost for longer, more specific queries
        if len(doc) > 3:
            confidence += 0.1

        # Cap at 1.0
        return min(confidence, 1.0)

    def _determine_urgency(self, text, sentiment):
        """
        Determine urgency level based on keywords and sentiment.

        Args:
            text (str): Input text
            sentiment (float): Sentiment polarity

        Returns:
            str: Urgency level ('low', 'medium', 'high')
        """
        text_lower = text.lower()
        urgency_keywords = ['urgent', 'emergency', 'asap', 'now', 'immediately', 'quickly']

        if any(keyword in text_lower for keyword in urgency_keywords):
            return 'high'
        elif sentiment < -0.5 or any(word in text_lower for word in ['help', 'problem', 'issue']):
            return 'medium'
        else:
            return 'low'

    def _update_context(self, intent):
        """
        Update context history with the current intent.

        Args:
            intent (str): Current intent
        """
        if intent != 'unknown':
            self.context_history.append(intent)
            # Keep only last 10 intents
            if len(self.context_history) > 10:
                self.context_history.pop(0)

    def get_context(self):
        """
        Get current context history.

        Returns:
            list: List of previous intents
        """
        return self.context_history.copy()