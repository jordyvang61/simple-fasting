"""Builds assets/index.html from app.html and stages.txt.

Each stage in stages.txt is a block separated by a blank line:
  start hour|title|summary
  heading|text          (one line for each change)
  feel|text             (always last)
"""
from pathlib import Path
import json

END = 168
root = Path(__file__).resolve().parent


def load_stages():
    stages = []
    for block in (root / 'stages.txt').read_text(encoding='utf8').strip().split('\n\n'):
        head, *lines = block.splitlines()
        start, title, summary = head.split('|')
        changes = [line.split('|') for line in lines]
        assert all(len(c) == 2 for c in changes), title
        key, feel = changes.pop()
        assert key == 'feel' and changes, title
        stages.append(dict(start=int(start), title=title, summary=summary, changes=changes, feel=feel))
    for stage, following in zip(stages, stages[1:] + [dict(start=END)]):
        stage['end'] = following['start']
        assert stage['end'] > stage['start'], stage['title']
    assert stages[0]['start'] == 0
    return stages


if __name__ == '__main__':
    data = json.dumps(load_stages(), ensure_ascii=False)
    html = (root / 'app.html').read_text(encoding='utf8').replace('/*DATA*/', data)
    (root / 'assets').mkdir(exist_ok=True)
    (root / 'assets/index.html').write_text(html, encoding='utf8', newline='\n')
