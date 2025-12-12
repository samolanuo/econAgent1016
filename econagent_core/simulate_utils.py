import sys
import numpy as np
import matplotlib.pyplot as plt
import yaml
import pandas as pd
import seaborn as sns
import re
import os
import multiprocessing
import scipy
import requests
import json
from pathlib import Path

save_path = './'

brackets = list(np.array([0, 97, 394.75, 842, 1607.25, 2041, 5103])*100/12)
quantiles = [0, 0.25, 0.5, 0.75, 1.0]

from datetime import datetime
world_start_time = datetime.strptime('2001.01', '%Y.%m')

prompt_cost_1k, completion_cost_1k = 0.001, 0.002
log_path = Path(__file__).resolve().parent / 'simulation_run.log'

def prettify_document(document: str) -> str:
    # Remove sequences of whitespace characters (including newlines)
    cleaned = re.sub(r'\s+', ' ', document).strip()
    return cleaned


def log_api_interaction(dialogs, response_text, cost, status, error_message=None):
    # Keep previews short to avoid bloating the log file
    request_preview = []
    for msg in dialogs or []:
        if not isinstance(msg, dict):
            continue
        role = msg.get('role', 'unknown')
        content = msg.get('content', '')
        request_preview.append({
            'role': role,
            'content': content[:200]
        })
    entry = {
        'timestamp': datetime.utcnow().isoformat() + 'Z',
        'status': status,
        'cost': cost,
        'request_preview': request_preview,
        'response_preview': (response_text or '')[:500]
    }
    if error_message:
        entry['error'] = error_message
    try:
        with log_path.open('a', encoding='utf-8') as log_file:
            log_file.write(json.dumps(entry, ensure_ascii=False) + '\n')
    except Exception:
        pass


def get_multiple_completion(dialogs, num_cpus=15, temperature=0, max_tokens=100):
    from functools import partial
    if not dialogs:
        return [], 0
    get_completion_partial = partial(get_completion, temperature=temperature, max_tokens=max_tokens)
    pool_size = max(1, min(num_cpus, len(dialogs)))
    with multiprocessing.Pool(processes=pool_size) as pool:
        results = pool.map(get_completion_partial, dialogs)
    total_cost = sum([cost for _, cost in results])
    return [response for response, _ in results], total_cost

def get_completion(dialogs, temperature=0, max_tokens=100):
    api_key = 'sk-OQNCA2cZNEq8fg0IYElmF96dBJqIMMSwphTuEjORNovKle0n'
    api_url = 'https://api.suanli.cn/v1/chat/completions'
    model_name = 'free:QwQ-32B'
    import time
    
    max_retries = 20
    for i in range(max_retries):
        try:
            response = requests.post(
                api_url,
                headers={
                    'Authorization': f'Bearer {api_key}',
                    'Content-Type': 'application/json',
                },
                json={
                    'model': model_name,
                    'messages': dialogs,
                    'temperature': temperature,
                    'max_tokens': max_tokens,
                },
                timeout=120,
            )
            response.raise_for_status()
            data = response.json()
            choices = data.get('choices')
            if not choices:
                raise ValueError('No choices returned from QwQ API.')
            prompt_tokens = data.get('usage', {}).get('prompt_tokens', 0)
            completion_tokens = data.get('usage', {}).get('completion_tokens', 0)
            this_cost = prompt_tokens/1000*prompt_cost_1k + completion_tokens/1000*completion_cost_1k
            content = choices[0].get('message', {}).get('content', '')
            log_api_interaction(dialogs, content, this_cost, status='success')
            return content, this_cost
        except Exception as e:
            if i < max_retries - 1:
                time.sleep(6)
            else:
                error_message = f"An error of type {type(e).__name__} occurred: {e}"
                print(error_message)
                log_api_interaction(dialogs, '', 0, status='error', error_message=error_message)
                return "Error", 0

def format_numbers(numbers):
    return '[' + ', '.join('{:.2f}'.format(num) for num in numbers) + ']'

def format_percentages(numbers):
    return '[' + ', '.join('{:.2%}'.format(num) for num in numbers) + ']'
