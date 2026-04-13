import platform
import subprocess
import os
from datetime import datetime
import requests
import pyautogui
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
import psutil
import time
import logging


class TaskExecutor:
    def __init__(self):
        self.handlers = {
            'open_app': self._handle_open_app,
            'search_web': self._handle_search_web,
            'control_device': self._handle_control_device,
            'media_control': self._handle_media_control,
            'get_weather': self._handle_get_weather,
            'get_time': self._handle_get_time,
            'schedule_task': self._handle_schedule_task,
            'make_call': self._handle_make_call,
            'send_message': self._handle_send_message,
        }

    def execute_task(self, intent_data):
        """
        Execute a task based on intent and entities from NLP.

        Args:
            intent_data (dict): Contains 'intent', 'entities', etc.

        Returns:
            dict: {'status': 'success'/'error', 'result': any, 'error': str}
        """
        intent = intent_data.get('intent')
        entities = intent_data.get('entities', [])

        if intent not in self.handlers:
            return {
                'status': 'error',
                'result': None,
                'error': f"Unknown intent: {intent}"
            }

        try:
            logging.info(f"Executing task for intent: {intent} with entities: {entities}")
            result = self.handlers[intent](entities)
            logging.info(f"Task execution result: {result}")
            return {
                'status': 'success',
                'result': result,
                'error': None
            }
        except Exception as e:
            logging.error(f"Task execution failed for intent {intent}: {e}")
            return {
                'status': 'error',
                'result': None,
                'error': str(e)
            }

    def _handle_open_app(self, entities):
        """Launch an application."""
        app_name = None
        for ent in entities:
            if ent.get('label') == 'APP':
                app_name = ent.get('text')
                break
        if not app_name:
            raise ValueError("No app_name provided")

        system = platform.system()
        try:
            if system == "Windows":
                subprocess.run(["start", app_name], shell=True, check=True)
            elif system == "Darwin":  # macOS
                subprocess.run(["open", "-a", app_name], check=True)
            elif system == "Linux":
                # Try common ways to open apps on Linux
                subprocess.run([app_name], check=True)
            else:
                raise ValueError(f"Unsupported platform: {system}")

            return f"Opened {app_name}"
        except subprocess.CalledProcessError as e:
            raise ValueError(f"Failed to open {app_name}: {e}")

    def _handle_search_web(self, entities):
        """Perform a web search using Selenium."""
        query = None
        for ent in entities:
            if ent.get('label') == 'SEARCH_QUERY':
                query = ent.get('text')
                break
        if not query:
            raise ValueError("No search query provided")

        try:
            # Use Chrome in headless mode for automation
            options = webdriver.ChromeOptions()
            options.add_argument('--headless')
            driver = webdriver.Chrome(options=options)

            driver.get("https://www.google.com")
            search_box = driver.find_element("name", "q")
            search_box.send_keys(query)
            search_box.send_keys(Keys.RETURN)

            time.sleep(2)  # Wait for results
            title = driver.title
            driver.quit()

            return f"Searched for '{query}'. Page title: {title}"
        except Exception as e:
            raise ValueError(f"Failed to perform web search: {e}")

    def _handle_control_device(self, entities):
        """Control device settings like volume or brightness."""
        # Parse action from entities
        action = None
        device = 'volume'  # default
        for ent in entities:
            text = ent.get('text', '').lower()
            if 'up' in text or 'increase' in text:
                action = 'up'
            elif 'down' in text or 'decrease' in text:
                action = 'down'
            elif 'mute' in text:
                action = 'mute'
            if 'brightness' in text:
                device = 'brightness'

        if not action:
            raise ValueError("No action specified for device control")

        if device == 'volume':
            if action == 'up':
                pyautogui.press('volumeup')
                return "Increased volume"
            elif action == 'down':
                pyautogui.press('volumedown')
                return "Decreased volume"
            elif action == 'mute':
                pyautogui.press('volumemute')
                return "Toggled mute"
            else:
                raise ValueError(f"Unknown volume action: {action}")
        elif device == 'brightness':
            # Brightness control may not be directly available via pyautogui
            # This is a placeholder
            if action in ['up', 'down']:
                return f"Brightness {action} - Note: Brightness control requires system-specific APIs"
            else:
                raise ValueError(f"Unknown brightness action: {action}")
        else:
            raise ValueError(f"Unknown device: {device}")

    def _handle_media_control(self, entities):
        """Control media playback."""
        action = None
        for ent in entities:
            text = ent.get('text', '').lower()
            if 'play' in text or 'pause' in text:
                action = 'play_pause'
            elif 'next' in text:
                action = 'next'
            elif 'previous' in text or 'prev' in text:
                action = 'previous'
        if not action:
            raise ValueError("No media action provided")

        if action == 'play_pause':
            pyautogui.press('playpause')
            return "Toggled play/pause"
        elif action == 'next':
            pyautogui.press('nexttrack')
            return "Skipped to next track"
        elif action == 'previous':
            pyautogui.press('prevtrack')
            return "Went to previous track"
        else:
            raise ValueError(f"Unknown media action: {action}")

    def _handle_get_weather(self, entities):
        """Fetch weather information."""
        location = 'current'  # default
        for ent in entities:
            if ent.get('label') in ['GPE', 'LOC']:  # spaCy location labels
                location = ent.get('text')
                break

        try:
            # Using wttr.in which doesn't require API key
            url = f"https://wttr.in/{location}?format=j1"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()

            current = data['current_condition'][0]
            temp = current['temp_C']
            weather_desc = current['weatherDesc'][0]['value']
            humidity = current['humidity']

            return f"Weather in {location}: {temp}°C, {weather_desc}, Humidity: {humidity}%"
        except requests.RequestException as e:
            raise ValueError(f"Failed to fetch weather: {e}")

    def _handle_get_time(self, entities):
        """Get current time and date."""
        now = datetime.now()
        return f"Current time: {now.strftime('%Y-%m-%d %H:%M:%S')}"

    def _handle_schedule_task(self, entities):
        """Schedule a task (placeholder implementation)."""
        task = None
        time = None
        for ent in entities:
            text = ent.get('text', '').lower()
            if 'remind' in text or 'schedule' in text:
                # Extract task and time from text, but for now placeholder
                pass
        # For now, just acknowledge
        return "Task scheduling acknowledged (full implementation requires additional setup)"

    def _handle_make_call(self, entities):
        """Make a call (placeholder)."""
        contact = None
        for ent in entities:
            if ent.get('label') == 'PERSON':
                contact = ent.get('text')
                break
        if contact:
            return f"Call to {contact} - Placeholder: Requires phone integration setup"
        else:
            return "Call - Placeholder: Requires phone integration setup"

    def _handle_send_message(self, entities):
        """Send a message (placeholder)."""
        contact = None
        message = None
        for ent in entities:
            if ent.get('label') == 'PERSON':
                contact = ent.get('text')
            # Message might be the rest, but placeholder
        if contact:
            return f"Message to {contact} - Placeholder: Requires messaging app integration"
        else:
            return "Message - Placeholder: Requires messaging app integration"