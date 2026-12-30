"""Makes the .vcf files and team.txt from contacts.csv. Run by GitHub before build.py.

One row per card, in the order shown on the page. Card file and photo are named
after "fn". "active" false hides the card. The "Việt Gigs" row is the big card.
"""
import csv
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAIN = "Việt Gigs"
ALWAYS_ACTIVE = {MAIN, "Chiêu Phương"}
FIELDS = [("phone", "TEL", "CELL"), ("email", "EMAIL", "INTERNET")]
COLUMNS = ({"fn", "active", "last", "first", "org", "title", "tagline", "website"}
           | {f"{f[0]}{n}" for f in FIELDS for n in (1, 2, 3)})
PHONE = re.compile(r"\+?\d{10,15}")
EMAIL = re.compile(r'[^@\s<>"?&;,]+@[^@\s<>"?&;,]+\.[^@\s<>"?&;,]+')


WEBSITE = re.compile(r"""https?://[^\s<>"'|/]+\.[^\s<>"'|]+""", re.IGNORECASE)


class Mistake(ValueError):
    """Something in contacts.csv that the editor has to fix."""


def clean(value):
    return unicodedata.normalize("NFC", (value or "").strip())


def escape(value):
    for old, new in (("\\", "\\\\"), (";", "\\;"), (",", "\\,")):
        value = value.replace(old, new)
    return value


def vcard(row):
    lines = ["BEGIN:VCARD", "VERSION:3.0",
             f"N:{escape(row['last'])};{escape(row['first'])};;;", f"FN:{row['fn']}"]
    if row["org"]:
        lines.append(f"ORG:{escape(row['org'])}")
    if row["title"]:
        lines.append(f"TITLE:{escape(row['title'])}")
    for column, prop, default in FIELDS:
        found_one = False
        for n in (1, 2, 3):
            value = row[f"{column}{n}"]
            if not value:
                continue
            kind, colon, rest = value.partition(":")
            kind, value = (kind.strip().upper(), rest.strip()) if colon else (default, value)
            if colon and kind not in ("CELL", "HOME", "WORK"):
                raise Mistake(f"{column}{n}: the type must be cell, home or work")
            if column == "phone":
                value = re.sub(r"[\s().-]", "", value)
                if not PHONE.fullmatch(value):
                    raise Mistake(f"{column}{n}: this phone number does not look right. Example: +17145551234")
            elif not EMAIL.fullmatch(value):
                raise Mistake(f"{column}{n}: this email does not look right (one address per box)")
            lines.append(f"{prop};TYPE={kind}:{value}")
            found_one = True
        if not found_one:
            raise Mistake(f"a shown card needs at least one {column}")
    if row["website"]:
        site = row["website"] if "://" in row["website"] else "https://" + row["website"]
        if not WEBSITE.fullmatch(site):
            raise Mistake("website: this does not look right. Example: https://example.com")
        lines.append(f"URL:{site}")
    lines.append("END:VCARD")
    return "\r\n".join(lines) + "\r\n"


def read_cards(csv_path):
    """Returns ({file name: vCard text}, team.txt text). Raises Mistake, writing nothing."""
    cards, team, seen, listed = {}, [], set(), set()
    try:
        text = Path(csv_path).read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise Mistake("contacts.csv: save it as UTF-8 so Vietnamese letters work")
    reader = csv.DictReader(text.splitlines())
    if set(reader.fieldnames or []) != COLUMNS:
        raise Mistake("contacts.csv: the first line (column names) was changed")
    for number, raw in enumerate(reader, start=2):
        where = f"contacts.csv line {number}"
        if None in raw:
            raise Mistake(f'{where}: too many commas. Put text that has a comma inside "quotes"')
        row = {k: clean(v) for k, v in raw.items()}
        if not any(row.values()):
            continue
        fn, active = row["fn"], row["active"].lower()
        listed.add(fn)
        if active not in ("true", "false"):
            raise Mistake(f"{where}: active must be true or false")
        if active == "false":
            if fn in ALWAYS_ACTIVE:
                raise Mistake(f"{where}: {fn} must stay true")
            continue
        if not fn or any(c in fn for c in ',;\\<>:"/|?*#%') or fn != fn.strip(" ."):
            raise Mistake(f"{where}: fn (the name) is empty or has a symbol that a file name cannot hold")
        if "|" in row["title"] + row["tagline"]:
            raise Mistake(f"{where}: title and tagline cannot contain |")
        try:
            card = vcard(row)
        except Mistake as mistake:
            raise Mistake(f"{where}: {mistake}")
        if fn.casefold() in seen:
            raise Mistake(f"{where}: the name {fn} is used twice")
        seen.add(fn.casefold())
        cards[fn + ".vcf"] = card
        if fn != MAIN:
            team.append(f"{fn} | {row['title']} | {row['tagline']}")
    for fn in sorted(ALWAYS_ACTIVE - listed):
        raise Mistake(f"contacts.csv: the {fn} line is missing")
    return cards, "\n".join(team) + "\n"


def write(csv_path, out_dir):
    cards, team = read_cards(csv_path)
    for name, text in cards.items():
        (Path(out_dir) / name).write_bytes(text.encode("utf-8"))
    (Path(out_dir) / "team.txt").write_text(team, encoding="utf-8", newline="\n")
    return list(cards)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        print("\n".join(write(ROOT / "contacts.csv", ROOT)))
    except Mistake as mistake:
        print("The page was NOT updated. The old version is still online. Please fix:")
        print(f"::error::{mistake}")
        sys.exit(1)
