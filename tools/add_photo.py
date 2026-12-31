#!/usr/bin/env python3
"""写真をホームページに追加する。
使い方: python3 tools/add_photo.py 2027-1-11 写真1.jpg 写真2.jpg [--place 会場] [--title 内容] [--caption 説明]
会場と内容は、index.html の EVENTS に同じ日の公演があれば自動で入る。
撮影場所などの埋め込み情報は消し、向きを直して縮小する。HEIC は pillow-heif が必要。"""
import argparse, datetime, json, re, sys
from pathlib import Path
from PIL import Image, ImageOps
try:
    import pillow_heif; pillow_heif.register_heif_opener()
except ImportError:
    pass

root = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument('date'); ap.add_argument('files', nargs='+')
for o in ('place', 'title', 'caption'): ap.add_argument('--' + o, default='')
a = ap.parse_args()
y, m, d = map(int, a.date.split('-'))
date = datetime.date(y, m, d).isoformat()

ev = re.search(rf"^\[{y},{m},{d},'[^']*','([^']*)','[^']*','([^']*)'", (root/'index.html').read_text('utf-8'), re.M)
place = a.place or (ev[1] if ev else '')
title = a.title or (ev[2] if ev else '')
if not ev and not a.place: print('注意: 同じ日の公演が見つかりません。写真のページだけに載ります。', file=sys.stderr)

js = root/'photos.js'
head, body = js.read_text('utf-8').split('window.PHOTOS = ')
photos = json.loads(body.strip().rstrip(';'))
(root/'photos').mkdir(exist_ok=True)
n = max([int(re.search(r'-(\d+)\.jpg$', p['file'])[1]) for p in photos if p['date'] == date], default=0)
for f in a.files:
    n += 1
    im = ImageOps.exif_transpose(Image.open(f)).convert('RGB')
    clean = Image.new('RGB', im.size); clean.paste(im)
    item = {'date': date, 'file': f'photos/{date}-{n:02}.jpg', 'thumb': f'photos/{date}-{n:02}-s.jpg', 'place': place, 'title': title, 'caption': a.caption}
    for key, size, q in (('file', 1600, 85), ('thumb', 600, 80)):
        c = clean.copy(); c.thumbnail((size, size), Image.LANCZOS)
        c.save(root/item[key], quality=q, optimize=True, progressive=True)
    photos.append(item)
photos.sort(key=lambda p: p['file'])
js.write_text(head + 'window.PHOTOS = ' + json.dumps(photos, ensure_ascii=False, indent=1) + ';\n', 'utf-8')
print(f'{len(a.files)}枚を追加しました（{date} {place}）')
