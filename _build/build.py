"""Builds the public page from the .vcf files, team.txt and images/. Run by GitHub on every change."""
import html, re, shutil, sys, unicodedata
from pathlib import Path
from urllib.parse import quote
import cv2, numpy as np, segno
from PIL import Image, ImageOps
import pillow_heif
from from_csv import MAIN

pillow_heif.register_heif_opener()
ROOT = Path(__file__).resolve().parent.parent
HERE, OUT = ROOT / '_build', ROOT / '_site'
PHOTO_TYPES = {'.jpg', '.jpeg', '.png', '.heic', '.heif', '.webp'}
ICONS = {
    'Call': '<path d="M6.6 3.5h2.6l1.5 4.2-2 1.5a12 12 0 0 0 6.1 6.1l1.5-2 4.2 1.5v2.6a2.1 2.1 0 0 1-2.3 2.1A16.4 16.4 0 0 1 4.5 5.8a2.1 2.1 0 0 1 2.1-2.3z"/>',
    'Text': '<path d="M5.5 4.5h13a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H11l-4.5 3.7v-3.7h-1a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2z"/><path d="M8 10.5h.01M12 10.5h.01M16 10.5h.01"/>',
    'Website': '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c3 3.2 3 13.8 0 17M12 3.5c-3 3.2-3 13.8 0 17"/>',
    'Email': '<rect x="3" y="5" width="18" height="14" rx="2.2"/><path d="M3.8 7l8.2 6 8.2-6"/>',
}
problems = []


def read_contact(path):
    """Returns the contact's details, noting anything that would break the page."""
    name = path.name
    if not path.exists():
        problems.append(f'{name}: this file is missing.')
        return None
    try:
        text = path.read_text(encoding='utf-8-sig')
    except UnicodeDecodeError:
        problems.append(f'{name}: save this file as UTF-8 so Vietnamese letters work.')
        return None
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    if not lines or lines[0].upper() != 'BEGIN:VCARD' or lines[-1].upper() != 'END:VCARD':
        problems.append(f'{name}: it must start with BEGIN:VCARD and end with END:VCARD.')
        return None
    c = {'TEL': '', 'EMAIL': '', 'TITLE': '', 'FN': '', 'URL': ''}
    for l in lines:
        key, _, value = l.partition(':')
        key = key.split(';')[0].upper()
        if key in c and not c[key]:
            c[key] = value.strip()
    if not c['FN']:
        problems.append(f'{name}: the FN: line (the name) is missing or empty.')
    tel = re.sub(r'[\s().-]', '', c['TEL'])
    if not re.fullmatch(r'\+?\d{10,15}', tel):
        problems.append(f'{name}: the phone number "{c["TEL"]}" does not look right. Example: +17145551234')
    if not re.fullmatch(r'[^@\s<>"?&]+@[^@\s<>"?&]+\.[^@\s<>"?&]+', c['EMAIL']):
        problems.append(f'{name}: the email "{c["EMAIL"]}" does not look right.')
    c['FN'] = unicodedata.normalize('NFC', c['FN'])
    c['TEL'], c['LINES'] = tel, lines
    return c


def set_role(c, role):
    """Puts the role from team.txt into the contact, so the page, saved contact and QR code all agree."""
    if role:
        c['TITLE'] = role
        safe = re.sub(r'([\\,;])', r'\\\1', role)
        lines = [l for l in c['LINES'] if l.partition(':')[0].split(';')[0].upper() != 'TITLE']
        at = next((i for i, l in enumerate(lines) if l.upper().startswith('TEL')), len(lines) - 1)
        c['LINES'] = lines[:at] + ['TITLE:' + safe] + lines[at:]


def make_photo(key):
    """Converts, crops around the face and shrinks images/<key>.*; returns True if there is a photo."""
    folder = ROOT / 'images'
    found = sorted(p for p in folder.glob('*') if unicodedata.normalize('NFC', p.stem).casefold() == key.casefold() and p.suffix.lower() in PHOTO_TYPES) if folder.exists() else []
    if not found:
        return False
    if len(found) > 1:
        problems.append(f'images: there is more than one photo for {key} ({", ".join(p.name for p in found)}). Delete the old one.')
        return False
    try:
        img = ImageOps.exif_transpose(Image.open(found[0])).convert('RGB')
    except Exception:
        problems.append(f'images/{found[0].name}: this photo could not be opened. Try saving it as a JPG.')
        return False
    w, h = img.size
    scale = 800 / max(w, h) if max(w, h) > 800 else 1
    gray = cv2.cvtColor(np.array(img.resize((max(1, round(w * scale)), max(1, round(h * scale))))), cv2.COLOR_RGB2GRAY)
    finder = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    faces = finder.detectMultiScale(cv2.equalizeHist(gray), 1.1, 6, minSize=(40, 40))
    if len(faces):
        x, y, fw, fh = (v / scale for v in max(faces, key=lambda f: f[2] * f[3]))
        side = min(max(fw, fh) * 2.3, w, h)
        cx, cy = x + fw / 2, y + fh * 0.6
        print(f'{key}: photo cropped around the face')
    else:
        side = min(w, h)
        cx, cy = w / 2, side / 2 + (h - side) * 0.25
        print(f'{key}: no face found, photo cropped to the upper middle')
    left, top = min(max(cx - side / 2, 0), w - side), min(max(cy - side / 2, 0), h - side)
    (OUT / 'images').mkdir(exist_ok=True)
    img.crop(tuple(round(v) for v in (left, top, left + side, top + side))).resize((600, 600), Image.LANCZOS).save(OUT / 'images' / f'{key}.jpg', quality=85, optimize=True)
    return True


def card(key, tagline, c):
    e = lambda s: html.escape(s, quote=True)
    n = e(c['FN'])
    drawing = HERE / f'drawing-{key}.svg'
    url = quote(key)
    if make_photo(key):
        picture = f'<img src="images/{url}.jpg" alt="">'
    elif drawing.exists():
        picture = drawing.read_text(encoding='utf-8').strip()
    else:
        picture = f'<span class="letter" aria-hidden="true">{e(c["FN"][:1])}</span>'
    qr = segno.make('\r\n'.join(c['LINES']), error='l', micro=False, encoding='utf-8', boost_error=False)
    code = qr.svg_inline(scale=1, omitsize=True, border=1, dark='#12382C', light='#FFFFFF').replace('<svg ', f'<svg role="img" aria-label="QR code to save {n}" ', 1)
    links = {'Call': 'tel:' + c['TEL'], 'Text': 'sms:' + c['TEL'], 'Email': 'mailto:' + c['EMAIL']}
    if c['URL']:
        links['Website'] = c['URL']
    icons = '\n'.join(f'          <a href="{e(u)}" aria-label="{k} {n}" title="{k}"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[k]}</svg></a>' for k, u in links.items())
    role = f'\n        <p class="role">{e(c["TITLE"])}</p>' if c['TITLE'] else ''
    tag = f'\n        <p class="tag" lang="vi">{e(tagline)}</p>' if tagline else ''
    return f'''
    <li class="person">
      <div class="who">
        <a class="pic" href="{url}.vcf" aria-label="Save {n} to contacts">{picture}</a>
        <h2 lang="vi">{n}</h2>{role}{tag}
      </div>
      <div class="acts">
        <a class="save" href="{url}.vcf">Save Contact</a>
        <div class="row">
{icons}
        </div>
        <div class="qr">{code}</div>
      </div>
    </li>'''


def read_motto():
    """First line is Vietnamese, second is English; either can be left out by deleting it."""
    path = ROOT / 'motto.txt'
    if not path.exists():
        return ''
    try:
        lines = [l.strip() for l in path.read_text(encoding='utf-8-sig').splitlines()]
    except UnicodeDecodeError:
        problems.append('motto.txt: save this file as UTF-8 so Vietnamese letters work.')
        return ''
    lines = [l for l in lines if l and not l.startswith('#')]
    if len(lines) > 2:
        problems.append(f'motto.txt: it has {len(lines)} lines, but there is only room for 2 (Vietnamese, then English).')
    styles = ['<p class="motto" lang="vi">', '<p class="motto en">']
    return ''.join(s + html.escape(l) + '</p>' for s, l in zip(styles, lines))


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    main_card = read_contact(ROOT / f'{MAIN}.vcf')
    motto = read_motto()
    cards, contacts = [], {}
    for line in (ROOT / 'team.txt').read_text(encoding='utf-8-sig').splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = [part.strip() for part in line.split('|')]
        if len(parts) > 3:
            problems.append(f'team.txt: the line "{line}" has too many | marks. Use: file name | role | small line')
            continue
        key, role, tagline = parts + [''] * (3 - len(parts))
        contact = read_contact(ROOT / f'{key}.vcf')
        if contact and contact['FN']:
            set_role(contact, role)
            contacts[key] = contact['LINES']
            cards.append(card(key, tagline, contact))
    if problems:
        print('\nThe page was NOT updated. The old version is still online. Please fix:')
        for p in problems:
            print(f'::error::{p}')
        sys.exit(1)
    page = (HERE / 'template.html').read_text(encoding='utf-8')
    site = main_card['URL']
    page = page.replace('{{WEBSITE}}', f'\n      <a href="{html.escape(site, quote=True)}">Website</a>' if site else '')
    for k, v in {'FILE': quote(MAIN) + '.vcf', 'NAME': main_card['FN'], 'INITIAL': main_card['FN'][:1], 'TEL': main_card['TEL'], 'EMAIL': main_card['EMAIL']}.items():
        page = page.replace('{{' + k + '}}', html.escape(v, quote=True))
    (OUT / 'index.html').write_text(page.replace('{{MOTTO}}', motto).replace('{{CARDS}}', ''.join(cards)), encoding='utf-8')
    for f in ROOT.glob('*.vcf'):
        shutil.copy(f, OUT)
    for key, lines in contacts.items():
        (OUT / f'{key}.vcf').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'Page built with {len(cards)} people.')


main()
