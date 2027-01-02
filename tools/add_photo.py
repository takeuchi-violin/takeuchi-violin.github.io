#!/usr/bin/env python3
"""写真をホームページに追加する。日付は写真の撮影日時から決める。
  確認だけ: python3 tools/add_photo.py auto 写真1.jpg 写真2.jpg --check
  追加する: python3 tools/add_photo.py auto 写真1.jpg 写真2.jpg
  日付指定: python3 tools/add_photo.py 2027-1-11 写真1.jpg [--place 会場] [--title 内容] [--caption 説明] [--url 公式ページ]
  日付なし: python3 tools/add_photo.py none 写真1.jpg --title 名前   （「そのほかの写真」に名前ごとにまとまる）
午前4時より前の写真は、前の晩のライブとみなす。撮影日時のない写真が混ざるときは、何も追加せずに止まる。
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
html = (root/'index.html').read_text('utf-8')

def taken(f):
    """撮影日時（なければ None）。編集日時は当てにならないので使わない。"""
    ex = Image.open(f).getexif().get_ifd(0x8769)
    for tag in (0x9003, 0x9004):
        try:
            return datetime.datetime.strptime(str(ex.get(tag, '')).strip('\0 ')[:19], '%Y:%m:%d %H:%M:%S')
        except ValueError:
            pass

def event(d):
    m = re.search(rf"^\[{d.year},{d.month},{d.day},'[^']*','([^']*)','[^']*','([^']*)'", html, re.M)
    return (m[1], m[2]) if m else None

ap = argparse.ArgumentParser()
ap.add_argument('date'); ap.add_argument('files', nargs='+')
ap.add_argument('--check', action='store_true')
for o in ('place', 'title', 'caption', 'url'): ap.add_argument('--' + o, default='')
a = ap.parse_args()

if a.date == 'none' and not a.title: sys.exit('日付のない写真には --title が必要です。')
plan, unknown = [], False
for f in a.files:
    if a.date == 'none':
        print(f'{Path(f).name}: 日付なし → そのほかの写真「{a.title}」'); plan.append(('', datetime.datetime.min, f, ('', ''))); continue
    if a.date == 'auto':
        t = taken(f)
        if not t:
            unknown = True; print(f'{Path(f).name}: 撮影日時なし（日付を聞く）'); continue
        day, note = (t - datetime.timedelta(hours=4)).date(), f'撮影 {t:%Y-%m-%d %H:%M}'
    else:
        day, note = datetime.date(*map(int, a.date.split('-'))), '日付指定'
    ev = event(day)
    print(f'{Path(f).name}: {note} → {day} ' + (' / '.join(ev) if ev else '同じ日の公演なし（写真のページだけに載る）'))
    plan.append((day.isoformat(), t if a.date == 'auto' else datetime.datetime.min, f, ev or ('', '')))
if a.check: sys.exit()
if unknown: sys.exit('撮影日時のない写真があるため、何も追加していません。')
plan.sort(key=lambda p: p[:2])

js = root/'photos.js'
head, body = js.read_text('utf-8').split('window.PHOTOS = ')
photos = json.loads(body.strip().rstrip(';'))
(root/'photos').mkdir(exist_ok=True)
for date, _, f, ev in plan:
    n = max([int(re.search(r'-(\d+)\.jpg$', p['file'])[1]) for p in photos if p['date'] == date], default=0) + 1
    im = ImageOps.exif_transpose(Image.open(f)).convert('RGB')
    clean = Image.new('RGB', im.size); clean.paste(im)
    name = f"photos/{date or 'other'}-{n:02}"
    item = {'date': date, 'file': name + '.jpg', 'thumb': name + '-s.jpg',
            'place': a.place or ev[0], 'title': a.title or ev[1], 'caption': a.caption}
    if a.url: item['url'] = a.url
    for key, size, q in (('file', 1600, 85), ('thumb', 600, 80)):
        c = clean.copy(); c.thumbnail((size, size), Image.LANCZOS)
        c.save(root/item[key], quality=q, optimize=True, progressive=True)
    photos.append(item)
photos.sort(key=lambda p: p['file'])
js.write_text(head + 'window.PHOTOS = ' + json.dumps(photos, ensure_ascii=False, indent=1) + ';\n', 'utf-8')
print(f'{len(plan)}枚を追加しました')
