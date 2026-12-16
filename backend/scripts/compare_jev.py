"""
Experiment: how well does TypeSafe's Jev understand chat messages compared with the current rules?

Run from backend/:

    python scripts/compare_jev.py                 # current rules only
    python scripts/compare_jev.py --with-openai   # rules plus the OpenAI step the live chat uses for unclear messages
    python scripts/compare_jev.py --ask-openai    # also ask OpenAI the same three questions Jev is asked

Jev is included when TYPESAFE_API_KEY is set (in the environment or the project's .env). Only the made-up messages
below are sent. Add your own, ideally wording real visitors use: a test set written by one person favours their habits.
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

import django
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'habitatiq.settings')
os.environ['JEV_ENABLED'] = 'False'  # "current" means the chat without Jev
django.setup()

from services import ai_agent, jev_client  # noqa: E402  (need Django to be set up first)
from services.jev_client import JEV_URL, MIN_PROBABILITY, QUESTIONS  # noqa: E402

PRICE_PER_MILLION_INPUT_TOKENS = 0.042

DISCUSSED = ['Pune', 'Nashik']


def case(message, intent, metric=None, history_cities=()):
    """metric is only scored where given. A case with history_cities is one where a conversation came before."""
    return {'message': message, 'intent': intent, 'metric': metric, 'history_cities': list(history_cities)}


CASES = [
    # Plain requests the rules should already handle.
    case('Which city has the cleanest air?', 'recommendation', 'aqi'),
    case('Suggest a safe city', 'recommendation', 'crime_rate'),
    case('Best city for education?', 'recommendation', 'literacy_rate'),
    case('Which city has the best weather?', 'recommendation', 'avg_temperature'),
    case('Recommend a city for my family', 'recommendation', 'livability_score'),
    case('Compare Pune and Bengaluru', 'comparison'),
    case('Delhi vs Mumbai', 'comparison'),
    case('Tell me about Kochi', 'city_info'),
    case('How is the livability score calculated?', 'general_question'),
    case('What does AQI mean?', 'general_question'),
    case('Hi there', 'general_question'),
    # Meaning without the expected keywords.
    case('I hate crowds, where should we settle?', 'recommendation', 'population_density'),
    case('Where can I breathe easy?', 'recommendation', 'aqi'),
    case('My daughter has asthma, where should we move?', 'recommendation', 'aqi'),
    case('Somewhere my parents can walk alone at night', 'recommendation', 'crime_rate'),
    case('I cannot stand hot summers, where could I live?', 'recommendation', 'avg_temperature'),
    case('Where do most people know how to read?', 'recommendation', 'literacy_rate'),
    case('Somewhere quiet with lots of elbow room', 'recommendation', 'population_density'),
    case('We are retiring next year. Ideas?', 'recommendation', 'livability_score'),
    case('Is Surat a nice place to raise kids?', 'city_info'),
    case('Would you live in Patna?', 'city_info'),
    case('What is life like in Indore', 'city_info'),
    case('Pune or Nashik, which should I pick?', 'comparison'),
    case('Is Chennai safer than Hyderabad?', 'comparison', 'crime_rate'),
    # Words that contain a keyword by accident.
    case('Which city has a fair cost of living?', 'recommendation', 'livability_score'),
    case('I want to live near an airport', 'recommendation', 'livability_score'),
    case('Is it safe to say smaller cities are better?', 'general_question'),
    # Off topic.
    case('Write me a poem about monsoons', 'general_question'),
    case('What is 17 times 23?', 'general_question'),
    # Follow-ups.
    case('Which one is better for kids?', 'comparison', history_cities=DISCUSSED),
    case('Show me the detailed breakdown', 'comparison', history_cities=DISCUSSED),
    case('And the pollution there?', 'comparison', 'aqi', history_cities=DISCUSSED),
    case('Which of the two is less crowded?', 'comparison', 'population_density', history_cities=DISCUSSED),
    case('Now suggest something completely different', 'recommendation', history_cities=DISCUSSED),
    case('How is that score calculated?', 'general_question', history_cities=DISCUSSED),
]


def history_of(item):
    if not item['history_cities']:
        return []
    cities = item['history_cities']
    return [
        {'role': 'user', 'content': f'Compare {" and ".join(cities)}'},
        {'role': 'assistant', 'content': 'Here is the comparison.', 'cities': cities},
    ]


def current_answer(item, openai_client):
    """What the live chat decides today."""
    message = item['message']
    intent, _names, from_history, _clarification = ai_agent._resolve_request(
        message, ai_agent._clean_history(history_of(item)))
    if openai_client and intent == 'general_question':
        intent = ai_agent._classify_intent_with_ai(openai_client, message)
    return {
        'intent': intent,
        'metric': ai_agent._determine_metric_from_message(message) or 'livability_score',
        'is_follow_up': from_history,
    }


def jev_request(item):
    return jev_client.build_request(item['message'], item['history_cities'])


def jev_answer(item, api_key, session):
    """Returns (answers in the same shape as current_answer, probability of each choice, input tokens)."""
    for attempt in range(3):
        response = session.post(JEV_URL, json=jev_request(item), timeout=15,
                                headers={'Authorization': f'Bearer {api_key}'})
        if response.status_code != 429 or attempt == 2:
            break
        time.sleep(2 ** attempt)
    response.raise_for_status()
    body = response.json()
    answers = body['answers']
    chosen = {name: answers[name]['choice'] for name in ('intent', 'metric')}
    chosen['is_follow_up'] = answers['is_follow_up']['noul'] > 0.5
    probability = {name: answers[name]['probabilities'][chosen[name]] for name in ('intent', 'metric')}
    return chosen, probability, body['usage']['input_tokens']


def openai_answer(item, client):
    """OpenAI answering exactly what Jev is asked, with the same input and option descriptions."""
    prompt = (
        'Answer the questions about the message. Reply with one JSON object with the keys "intent" and "metric" '
        '(each one of the option names listed under criteria) and "is_follow_up" (true or false).\n\n'
        + json.dumps(QUESTIONS, indent=2)
    )
    response = client.chat.completions.create(
        model=ai_agent.settings.OPENAI_MODEL,
        messages=[
            {'role': 'system', 'content': prompt},
            {'role': 'user', 'content': json.dumps(jev_request(item)['state'])},
        ],
        response_format={'type': 'json_object'},
        max_tokens=60,
        temperature=0,
    )
    answer = json.loads(response.choices[0].message.content)
    return {field: answer.get(field) for field in QUESTIONS}


def timing(name, latencies):
    latencies = sorted(latencies)
    print(f'{name} latency: median {latencies[len(latencies) // 2] * 1000:.0f} ms, slowest {latencies[-1] * 1000:.0f} ms')


def expected_of(item):
    expected = {'intent': item['intent']}
    if item['metric']:
        expected['metric'] = item['metric']
    # Follow-up detection is scored on every case: a message with no earlier cities is never one.
    expected['is_follow_up'] = bool(item['history_cities']) and item['intent'] == 'comparison'
    return expected


def report(results, methods):
    print(f'\n{"":14}' + ''.join(f'{name:>18}' for name in methods))
    for field in ('intent', 'metric', 'is_follow_up'):
        rows = [r for r in results if field in r['expected']]
        cells = [f'{sum(r[m][field] == r["expected"][field] for r in rows)}/{len(rows)}' for m in methods]
        print(f'{field:14}' + ''.join(f'{cell:>18}' for cell in cells))

    print('\nMisses:')
    for r in results:
        for field, wanted in r['expected'].items():
            wrong = [f'{m}={r[m][field]}' for m in methods if r[m][field] != wanted]
            if wrong:
                print(f'  "{r["message"]}" [{field}, expected {wanted}] ' + ', '.join(wrong))


def main():
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument('--with-openai', action='store_true',
                        help='Add the OpenAI step the live chat uses (costs a little).')
    parser.add_argument('--ask-openai', action='store_true',
                        help='Also ask OpenAI the same three questions as Jev (costs a little).')
    args = parser.parse_args()

    client = None
    if args.with_openai or args.ask_openai:
        client = ai_agent._get_openai_client()
        if client is None:
            sys.exit('--with-openai and --ask-openai need OPENAI_API_KEY.')
    openai_client = client if args.with_openai else None

    api_key = os.environ.get('TYPESAFE_API_KEY', '')
    session = requests.Session()
    results, latencies, openai_latencies, tokens = [], [], [], 0

    for item in CASES:
        result = {'message': item['message'], 'expected': expected_of(item),
                  'current': current_answer(item, openai_client)}
        if args.ask_openai:
            started = time.perf_counter()
            result['openai asked'] = openai_answer(item, client)
            openai_latencies.append(time.perf_counter() - started)
        if api_key:
            started = time.perf_counter()
            try:
                chosen, probability, used = jev_answer(item, api_key, session)
            except (requests.RequestException, KeyError, ValueError) as error:
                sys.exit(f'Jev request failed on "{item["message"]}": {error}')
            latencies.append(time.perf_counter() - started)
            tokens += used
            result['jev'] = chosen
            # What the app would do: trust Jev when it is sure, otherwise keep the current answer.
            result['jev+fallback'] = {
                field: (result['current'][field]
                        if field in probability and probability[field] < MIN_PROBABILITY else value)
                for field, value in chosen.items()
            }
        results.append(result)

    methods = ['current'] + (['openai asked'] if args.ask_openai else []) + (['jev', 'jev+fallback'] if api_key else [])
    print(f'{len(CASES)} messages. "current" = rules{" + OpenAI" if openai_client else ""}.')
    report(results, methods)

    print()
    if args.ask_openai:
        timing(f'OpenAI ({ai_agent.settings.OPENAI_MODEL})', openai_latencies)
    if api_key:
        timing('Jev', latencies)
        print(f'Jev input tokens: {tokens} (about ${tokens * PRICE_PER_MILLION_INPUT_TOKENS / 1e6:.5f})')
    else:
        print('TYPESAFE_API_KEY is not set, so only the current behaviour was measured.')


if __name__ == '__main__':
    main()
