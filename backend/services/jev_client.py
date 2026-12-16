"""
TypeSafe's Jev reads a chat message: what the visitor wants, which quality of a city they care about, and whether
they are talking about the cities already discussed. It picks from the options below and writes no text.

It is optional (JEV_ENABLED) and every answer it is unsure about is left to the built-in rules, so chat keeps working
without it.
"""

import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)

JEV_URL = 'https://api.typesafe.ai/v1/systemone'
JEV_MODEL = 'jev-1.14.0'  # pinned, so a later model cannot change behaviour unnoticed
JEV_TIMEOUT_SECONDS = 3
MIN_PROBABILITY = 0.67  # a choice less likely than this is ignored
NOUL_YES, NOUL_NO = 0.7, 0.3  # a yes/no answer in between is ignored

QUESTIONS = {
    'intent': {
        'type': 'choice',
        'instructions': 'What does the user want from a website that rates Indian cities to live in?',
        'criteria': {
            'recommendation': 'Wants cities picked, ranked or suggested, including which city is best at something',
            'comparison': 'Wants two or more named cities compared',
            'city_info': 'Wants details about one specific city',
            'general_question': 'Asks how scores work or what a term means, greets, or talks about something else',
        },
    },
    'metric': {
        'type': 'choice',
        'instructions': 'Which quality of a city matters most in the message?',
        'criteria': {
            'aqi': 'Air quality or pollution',
            'crime_rate': 'Safety or crime',
            'literacy_rate': 'Education or literacy',
            'population_density': 'Crowding',
            'avg_temperature': 'Weather or climate',
            'livability_score': 'Overall, no particular quality, or something not listed here',
        },
    },
    'is_follow_up': {
        'type': 'noul',
        'instructions': 'Does the message refer to the cities discussed earlier without naming them?',
    },
}


def build_request(message: str, history_cities: list[str]) -> dict:
    """Only the message and the names of the cities already discussed are sent, not the conversation."""
    return {
        'model': JEV_MODEL,
        'state': {'message': message, 'cities_discussed_earlier': history_cities},
        'questions': QUESTIONS,
    }


def read_message(message: str, history_cities: list[str]) -> dict:
    """
    What Jev is sure about, as any of the keys "intent", "metric" and "is_follow_up". An empty dict means Jev is
    switched off or could not be reached.
    """
    if not (settings.JEV_ENABLED and settings.TYPESAFE_API_KEY):
        return {}

    try:
        response = requests.post(
            JEV_URL,
            json=build_request(message, history_cities),
            headers={'Authorization': f'Bearer {settings.TYPESAFE_API_KEY}'},
            timeout=JEV_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        answers = response.json()['answers']

        reading = {}
        for name in ('intent', 'metric'):
            choice = answers[name]['choice']
            if choice in QUESTIONS[name]['criteria'] and answers[name]['probabilities'][choice] >= MIN_PROBABILITY:
                reading[name] = choice
        yes = answers['is_follow_up']['noul']
        if yes >= NOUL_YES or yes <= NOUL_NO:
            reading['is_follow_up'] = yes >= NOUL_YES
        return reading
    except (requests.RequestException, KeyError, TypeError, ValueError):
        logger.warning('Jev request failed; using the built-in rules', exc_info=True)
        return {}
