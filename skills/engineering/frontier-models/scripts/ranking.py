#!/usr/bin/env python3
"""Rank models at high and xhigh effort on the Artificial Analysis Intelligence Index.

Usage: ranking.py
Output is one tab-separated row per model and effort, highest index first.
The site's own leaderboard table shows only each model's best effort; the
other efforts are in the page's embedded data, which this reads.
"""
import json
import sys
import urllib.request

URL = 'https://artificialanalysis.ai/leaderboards/models'
EFFORTS = ('high', 'xhigh')


def rows(page):
    """(index, cost per task, maker, model, effort) for each scored row at a wanted effort."""
    text = page.replace('\\"', '"')
    decoder = json.JSONDecoder()
    found = set()
    start = text.find('{"id":"')
    while start != -1:
        try:
            model, _ = decoder.raw_decode(text, start)
        except ValueError:
            model = {}
        effort = (model.get('suffix') or '').split(',')[0].lower()
        index, cost = model.get('intelligenceIndex'), model.get('intelligenceIndexCostPerTask')
        if effort in EFFORTS and index is not None and cost is not None and not model.get('deprecated'):
            found.add((index, cost, model['modelCreatorName'], model['release']['name'], effort))
        start = text.find('{"id":"', start + 1)
    return sorted(found, key=lambda row: (-row[0], row[1]))


def main():
    request = urllib.request.Request(URL, headers={'User-Agent': 'frontier-models-skill'})
    with urllib.request.urlopen(request, timeout=30) as response:
        ranked = rows(response.read().decode())
    if not ranked:
        sys.exit(f'No scores found: the page layout has changed. Read {URL} instead.')

    print('index\t$/task\tmaker\tmodel\teffort')
    for index, cost, maker, model, effort in ranked:
        maker, model = (name.encode('unicode_escape').decode() for name in (maker, model))
        print(f'{index:.2f}\t{cost:.2f}\t{maker}\t{model}\t{effort}')


if __name__ == '__main__':
    main()
