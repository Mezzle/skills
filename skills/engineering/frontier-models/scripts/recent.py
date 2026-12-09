#!/usr/bin/env python3
"""List models the major labs released recently, from the models.dev catalogue.

Usage: recent.py [--days N] [lab ...]
Labs are models.dev provider keys; the default set covers the major labs.
Output is one tab-separated row per model, newest first. It is a discovery
list: confirm each model on its lab's own models page before relying on it.
"""
import argparse
import json
import sys
import urllib.request
from datetime import date, timedelta

LABS = ['anthropic', 'openai', 'google', 'xai', 'meta', 'mistral', 'deepseek',
        'alibaba', 'moonshotai', 'zai', 'minimax']
URL = 'https://models.dev/api.json'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--days', type=int, default=120)
    parser.add_argument('labs', nargs='*', default=LABS)
    args = parser.parse_args()

    request = urllib.request.Request(URL, headers={'User-Agent': 'frontier-models-skill'})
    with urllib.request.urlopen(request, timeout=30) as response:
        catalogue = json.load(response)

    since = (date.today() - timedelta(days=args.days)).isoformat()
    rows = []
    for lab in args.labs:
        provider = catalogue.get(lab)
        if provider is None:
            print(f'warning: no provider {lab!r} on models.dev', file=sys.stderr)
            continue
        for model in provider['models'].values():
            released = model.get('release_date') or ''
            if released < since:
                continue
            cost = model.get('cost') or {}
            rows.append((released, lab, model['id'], model.get('name', ''),
                         model.get('status') or 'active',
                         str((model.get('limit') or {}).get('context', '')),
                         f"{cost.get('input', '')}/{cost.get('output', '')}",
                         model.get('knowledge') or ''))

    print('released\tlab\tid\tname\tstatus\tcontext\t$in/$out per Mtok\tknowledge')
    for row in sorted(rows, reverse=True):
        print('\t'.join(row))


if __name__ == '__main__':
    main()
