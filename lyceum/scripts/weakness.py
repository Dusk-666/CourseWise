"""Keep the active list compatible with old profiles and publish a Markdown view."""
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile
import html
import sys


def update(d, args):
    history = d.setdefault('weakness_history', {})
    active = dict.fromkeys(d.get('weak', []))
    for name in active:
        history.setdefault(name, [{'date': '旧记录', 'level': None, 'note': '待评估'}])

    def record(name, level, note):
        name, note = name.strip(), note.strip()
        if not name or not note or level not in (None, 1, 2, 3, 4, 5):
            raise ValueError('请提供知识点、1–5 星和具体表现')
        if level and level >= 4 and name not in history:
            raise ValueError('只能归档曾经暴露过的困难')
        events = history.setdefault(name, [])
        event = dict(date=date.today().isoformat(), level=level, note=note)
        if events and events[-1] == event:
            return
        events.append(event)
        active.pop(name, None)
        if not level or level < 4:
            active[name] = None

    for name in args.weak:
        if name.strip() not in active:
            record(name, None, '已发现困难，待评估')
    for name, level, note in args.rate:
        record(name, int(level), note)
    for name in args.understood:
        if name in active:
            record(name, 4, '已确认掌握')
    d['weak'] = list(active)


def stars(level):
    return '★' * level + '☆' * (5-level) if level else '待评估'


def summary(d, name):
    events = d.get('weakness_history', {}).get(name)
    if not events:
        return name
    last = events[-1]
    return f"{name}（{stars(last['level'])}，{last['note']}）"


def clean(value):
    return html.escape(' '.join(value.split()), quote=False).replace('|', '&#124;')


def render(d):
    history = d.get('weakness_history', {})
    active = d.get('weak', [])
    lines = [f"# {clean(d['title'])} · 薄弱知识点", '', '此区域自动更新，个人笔记请写在结束标记之后。']
    for title, names in [('待复习', list(reversed(active))),
                         ('已掌握归档', [n for n in history if n not in active])]:
        lines.extend(['', '## ' + title, ''])
        if not names:
            lines.append('暂无记录。')
            continue
        lines.extend(['| 知识点 | 熟练度 | 最近表现 |', '| --- | --- | --- |'])
        for name in names:
            events = history.get(name)
            last = events[-1] if events else dict(level=None, note='旧记录')
            lines.append(f"| {clean(name)} | {stars(last['level'])} | {clean(last['note'])} |")
    if history:
        lines.extend(['', '## 变化记录'])
        for name, events in history.items():
            lines.extend(['', '### ' + clean(name), ''])
            for e in events:
                lines.append(f"- {e['date']}　{stars(e['level'])}　{clean(e['note'])}")
    return '\n'.join(lines)


def sync(key, d):
    try:
        write_notes(key, d)
    except (OSError, ValueError) as exc:
        print('薄弱知识点.md 未同步，请告知学生并在恢复后重试：', exc, file=sys.stderr)


def write_notes(key, d):
    if not d.get('source'):
        return
    source = Path(d['source']).expanduser().resolve(strict=True)
    path = (source if source.is_dir() else source.parent) / '薄弱知识点.md'
    start = f'<!-- teach-course:{key}:start -->'
    end = f'<!-- teach-course:{key}:end -->'
    block = f'{start}\n\n{render(d)}\n\n{end}'
    if path.is_symlink():
        raise ValueError('薄弱知识点.md 是符号链接，未写入')
    old = path.read_text('utf-8') if path.exists() else ''
    if start in old or end in old:
        if old.count(start) != 1 or old.count(end) != 1 or old.index(start) >= old.index(end):
            raise ValueError('薄弱知识点.md 的自动更新标记异常，已保留原文')
        new = old.split(start)[0] + block + old.split(end)[1]
    else:
        new = old + ('\n\n' if old else '') + block + '\n'
    if old == new:
        return
    tmp = NamedTemporaryFile('w', encoding='utf-8', dir=path.parent, delete=False)
    try:
        with tmp:
            tmp.write(new)
        Path(tmp.name).replace(path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)
