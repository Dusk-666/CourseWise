"""Render a PDF page or a normalized rectangle as a static PNG."""
import argparse
from pathlib import Path


def render(source, page, target, crop):
    import pymupdf as pdf
    left, top, right, bottom = crop
    if not (0 <= left < right <= 1 and 0 <= top < bottom <= 1):
        raise ValueError('裁框需满足 0 ≤ 左 < 右 ≤ 1，0 ≤ 上 < 下 ≤ 1')
    if target.suffix.lower() != '.png':
        raise ValueError('请指定 PNG 文件')
    with pdf.open(source) as doc:
        if not 1 <= page <= len(doc):
            raise ValueError('页码越界')
        sheet = doc[page - 1]
        w, h = sheet.rect.width, sheet.rect.height
        clip = pdf.Rect(left*w, top*h, right*w, bottom*h)
        data = sheet.get_pixmap(clip=clip, dpi=192).tobytes('png')
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as out:
        out.write(data)
    print(target.resolve())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('page', type=int)
    parser.add_argument('target', type=Path)
    parser.add_argument('--crop', type=float, nargs=4, default=(0, 0, 1, 1))
    args = parser.parse_args()
    try:
        render(args.source, args.page, args.target, args.crop)
    except (OSError, ValueError, ImportError) as exc:
        parser.error(str(exc))
