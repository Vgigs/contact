import tempfile
import unittest
from pathlib import Path

from from_csv import Mistake, write

COLUMNS = "fn,active,last,first,org,title,phone1,phone2,phone3,email1,email2,email3,tagline,alias".split(",")


def row(alias, **cells):
    cells = {"fn": alias.title(), "active": "true", "phone1": "+17145550100",
             "email1": "a@example.com", **cells, "alias": alias}
    return ",".join(f'"{cells.get(c, "")}"' for c in COLUMNS)


class FromCsvTest(unittest.TestCase):
    def build(self, *rows, base=True):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)
        rows = ([row("vgigs"), row("cphuong")] if base else []) + list(rows)
        (self.out / "c.csv").write_text("\n".join([",".join(COLUMNS), *rows]), encoding="utf-8-sig")
        return write(self.out / "c.csv", self.out)

    def text(self, name):
        return (self.out / name).read_text(encoding="utf-8")

    def test_cards_and_team_in_row_order(self):
        names = self.build(row("phu", fn="Phú", title="Cook", tagline="Hi, all"))
        self.assertIn("phu.vcf", names)
        self.assertIn("Phú.vcf", names)
        self.assertIn("TITLE:Cook", self.text("Phú.vcf"))
        self.assertEqual(self.text("team.txt"), "cphuong |  | \nphu | Cook | Hi, all\n")

    def test_three_phones_and_emails_with_types(self):
        self.build(row("phu", phone2="work:+1 (714) 555-0101", phone3="home:+17145550102",
                       email2="home:b@example.com", email3="work:c@example.com"))
        for line in ("TEL;TYPE=CELL:+17145550100", "TEL;TYPE=WORK:+17145550101",
                     "TEL;TYPE=HOME:+17145550102", "EMAIL;TYPE=HOME:b@example.com",
                     "EMAIL;TYPE=WORK:c@example.com"):
            self.assertIn(line, self.text("phu.vcf"))

    def test_inactive_card_is_left_out(self):
        self.assertNotIn("phu.vcf", self.build(row("phu", active="FALSE")))
        self.assertEqual(self.text("team.txt"), "cphuong |  | \n")

    def test_mistakes_write_nothing(self):
        for bad in (row("phu", active="yes"), row("phu", phone1="123"), row("phu", email1="x"),
                    row("phu", email1=""), row("Phu!"), row("cphuong"), row("phu", title="a|b")):
            with self.assertRaises(Mistake, msg=bad):
                self.build(bad)
            self.assertEqual(list(self.out.glob("*.vcf")), [])

    def test_organization_and_founder_cannot_be_hidden_or_removed(self):
        with self.assertRaises(Mistake):
            self.build(row("vgigs", active="false"), row("cphuong"), base=False)
        with self.assertRaises(Mistake):
            self.build(row("vgigs"), base=False)

    def test_real_contacts_file_is_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(Path(__file__).resolve().parent.parent / "contacts.csv", tmp)


if __name__ == "__main__":
    unittest.main()
