"""Makes the .vcf files and team.txt from contacts.csv. Run by GitHub before build.py.

One row per card, in the order shown on the page. "alias" is the short file name
(cphuong -> cphuong.vcf, images/cphuong.jpg). A second copy is named after "fn".
"active" false hides the card. The "vgigs" row is the big card.
"""
import csv
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAIN = "vgigs"
ALWAYS_ACTIVE = {"vgigs", "cphuong"}
FIELDS = [("phone", "TEL", "CELL"), ("email", "EMAIL", "INTERNET")]
COLUMNS = ({"fn", "active", "last", "first", "org", "title", "tagline", "alias"}
           | {f"{f[0]}{n}" for f in FIELDS for n in (1, 2, 3)})
PHONE = re.compile(r"\+?\d{10,15}")
EMAIL = re.compile(r'[^@\s<>"?&;,]+@[^@\s<>"?&;,]+\.[^@\s<>"?&;,]+')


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
    lines.append("END:VCARD")
    return "\r\n".join(lines) + "\r\n"


def long_name(fn):
    stem = re.sub(r'[<>:"/|?*#%\x00-\x1f]', "", fn).strip(" .")
    return stem + ".vcf"


def read_cards(csv_path):
    """Returns ({file name: vCard text}, team.txt text). Raises Mistake, writing nothing."""
    cards, team, seen, aliases = {}, [], set(), set()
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
        alias, active = row["alias"], row["active"].lower()
        if not re.fullmatch(r"[a-z0-9-]+", alias):
            raise Mistake(f"{where}: alias needs small letters and numbers only, no accents or spaces")
        if alias in aliases:
            raise Mistake(f"{where}: the alias {alias} is used twice")
        aliases.add(alias)
        if active not in ("true", "false"):
            raise Mistake(f"{where}: active must be true or false")
        if active == "false":
            if alias in ALWAYS_ACTIVE:
                raise Mistake(f"{where}: {alias} must stay true")
            continue
        if not row["fn"] or any(c in row["fn"] for c in ",;\\"):
            raise Mistake(f"{where}: fn (the name) is empty or has a comma or semicolon")
        if "|" in row["title"] + row["tagline"]:
            raise Mistake(f"{where}: title and tagline cannot contain |")
        try:
            card = vcard(row)
        except Mistake as mistake:
            raise Mistake(f"{where}: {mistake}")
        names = [alias + ".vcf"]
        if long_name(row["fn"]).casefold() != names[0]:
            names.append(long_name(row["fn"]))
        for name in names:
            if name.casefold() in seen:
                raise Mistake(f"{where}: the name {row['fn']} is used twice")
            seen.add(name.casefold())
            cards[name] = card
        if alias != MAIN:
            team.append(f"{alias} | {row['title']} | {row['tagline']}")
    for alias in sorted(ALWAYS_ACTIVE - aliases):
        raise Mistake(f"contacts.csv: the {alias} line is missing")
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
