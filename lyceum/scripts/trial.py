"""Read or save the current learner's timing sample without touching course progress."""
import argparse
import json
import math

from home import ROOT, read, save


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--sample')
    cli.add_argument('--pages', type=int)
    cli.add_argument('--minutes', type=float, nargs='+')
    cli.add_argument('--mode', choices=('mental', 'oral', 'written', 'mixed'))
    cli.add_argument('--notes', default='')
    a = cli.parse_args()
    path = ROOT / 'trial-timing.json'
    history = read(path, {'samples': []})
    if any((a.sample is not None, a.pages is not None, a.minutes, a.mode, a.notes)):
        if not (a.sample and a.sample.strip() and a.pages and a.pages > 0 and a.mode
                and a.minutes and len(a.minutes) <= 2
                and all(math.isfinite(n) and n > 0 for n in a.minutes)
                and a.minutes[0] <= a.minutes[-1]):
            cli.error('请提供试读名、正文章节页数、正数耗时或递增区间，以及实际作答方式。')
        sample = dict(sample=a.sample, pages=a.pages, minutes=a.minutes, mode=a.mode,
                      per_page=[round(n/a.pages, 3) for n in a.minutes], notes=a.notes)
        if not history['samples'] or sample != history['samples'][-1]:
            history['samples'].append(sample)
            save(path, history)
    print(json.dumps(history, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
