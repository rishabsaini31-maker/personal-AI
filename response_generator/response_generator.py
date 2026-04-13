class ResponseGenerator:
    """
    Generates natural language responses based on task execution results and NLP context.
    """

    def __init__(self):
        self.templates = {
            'success': {
                'default': "Task completed successfully.",
                'high_urgency': "Done! I've handled that right away.",
                'low_sentiment': "I've completed the task as requested.",
                'high_sentiment': "Great! Task completed successfully."
            },
            'error': {
                'default': "I couldn't perform that action.",
                'high_urgency': "I'm sorry, there was an issue completing that urgently.",
                'low_sentiment': "Unfortunately, I encountered an error.",
                'high_sentiment': "Oops, something went wrong."
            },
            'info': {
                'default': "Here's the information you requested.",
                'high_urgency': "Quick update: ",
                'low_sentiment': "Here's what I found.",
                'high_sentiment': "Good news! "
            }
        }

        self.conversational_elements = {
            'greeting': ["Hello!", "Hi there!", "Hey!"],
            'acknowledgment': ["Got it.", "Understood.", "Alright."],
            'follow_up': ["Is there anything else I can help with?", "What else can I do for you?", "Need help with something else?"]
        }

    def generate_response(self, task_result, nlp_context):
        """
        Generate a natural language response based on task result and NLP context.

        Args:
            task_result (dict): Result from TaskExecutor with 'status', 'result', 'error'
            nlp_context (dict): Context from NLP with 'sentiment', 'urgency', etc.

        Returns:
            str: Spoken response string
        """
        status = task_result.get('status')
        result = task_result.get('result')
        error = task_result.get('error')

        sentiment = nlp_context.get('sentiment', 0.0)
        urgency = nlp_context.get('urgency', 'low')
        intent = nlp_context.get('intent', 'unknown')

        # Determine response type
        if status == 'success':
            response_type = 'success'
            base_template = self.templates['success']
        elif status == 'error':
            response_type = 'error'
            base_template = self.templates['error']
        else:
            response_type = 'info'
            base_template = self.templates['info']

        # Select template based on context
        if urgency == 'high':
            template = base_template.get('high_urgency', base_template['default'])
        elif sentiment < -0.2:
            template = base_template.get('low_sentiment', base_template['default'])
        elif sentiment > 0.2:
            template = base_template.get('high_sentiment', base_template['default'])
        else:
            template = base_template['default']

        # Build response
        response_parts = []

        # Add conversational acknowledgment
        response_parts.append(self._get_random_element(self.conversational_elements['acknowledgment']))

        # Add main response
        if status == 'success' and result:
            response_parts.append(f"{template} {result}")
        elif status == 'error' and error:
            response_parts.append(f"{template} {error}")
        else:
            response_parts.append(template)

        # Add follow-up for certain intents or if urgent
        if urgency == 'high' or intent in ['schedule_task', 'make_call', 'send_message']:
            response_parts.append(self._get_random_element(self.conversational_elements['follow_up']))

        # Join and ensure concise
        full_response = ' '.join(response_parts)
        return self._make_concise(full_response)

    def _get_random_element(self, elements_list):
        """Get a random element from a list."""
        import random
        return random.choice(elements_list) if elements_list else ""

    def _make_concise(self, response):
        """Ensure response is concise and TTS-friendly."""
        # Remove extra spaces, limit length if needed
        response = ' '.join(response.split())
        if len(response) > 200:  # Rough TTS limit
            response = response[:197] + "..."
        return response