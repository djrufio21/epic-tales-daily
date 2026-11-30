"""Track what the AI pictures cost against Raj's Google top ups.

  python tools/spend.py                      show spent, left and days left
  python tools/spend.py add NNN LOG [note]   add a line to aiart/ledger.csv from a run's log.txt
                                             (reads its "BILLED sheets=.. scenes=.." line)

Estimates only: Google's billing page is the real number. Costs include 8% SST, to be safe.
"""
import csv, datetime, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
B = json.loads((ROOT / "aiart/balance.json").read_text())
LEDGER = ROOT / "aiart/ledger.csv"


def rm(sheets, scenes):
    return (sheets * B["usd_per_sheet"] + scenes * B["usd_per_scene"]) * B["rm_per_usd"] * (1 + B["sst"])


def report():
    rows = list(csv.DictReader(LEDGER.open()))
    spent = sum(rm(int(r["sheets"]), int(r["scenes"])) for r in rows)
    topped = sum(t["rm"] for t in B["topups"])
    left = topped - spent
    days = left / rm(0, 7.5)  # 7 pictures a day plus the odd redo
    print(f"Topped up RM{topped:.2f}, spent about RM{spent:.2f}, left about RM{left:.2f} (about {days:.0f} days).")
    if left < B["alert_below_rm"]:
        print(f"TOP UP NEEDED: less than RM{B['alert_below_rm']} left.")
    return left


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "add":
        m = re.search(r"BILLED sheets=(\d+) scenes=(\d+)", pathlib.Path(sys.argv[3]).read_text())
        if not m:
            sys.exit("No BILLED line in that log")
        with LEDGER.open("a", newline="") as f:
            csv.writer(f).writerow([datetime.date.today().isoformat(), sys.argv[2], m[1], m[2], " ".join(sys.argv[4:])])
    report()
