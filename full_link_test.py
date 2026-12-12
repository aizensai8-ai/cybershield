"""Full-system test on links the models never saw.

Runs the same check the website uses (ML models + 18 expert rules + final verdict)
on:
  - current phishing links from the OpenPhish community feed (a plain-text list), and
  - well-known real websites from the Tranco top-sites list.

Any website name that appears anywhere in the PhiUSIIL training dataset is left out,
so every test link is new to the system. Links are only read as text: nothing is opened.

Usage (from the project folder):
  .venv\\Scripts\\python.exe full_link_test.py <openphish feed.txt> <tranco top-1m.csv.zip> [real-site count]
"""
import csv
import io
import json
import sys
import time
import zipfile
from collections import Counter
from pathlib import Path

import pandas as pd

from detector import analyze, PHISHING_LIMIT, SAFE_LIMIT
from url_tools import TRUSTED_DOMAINS, split_url
from train import DATA, get_host

ROOT = Path(__file__).parent
OUT = ROOT / "models" / "full_link_test.json"


def main():
    feed_path, tranco_path = Path(sys.argv[1]), Path(sys.argv[2])
    n_real = int(sys.argv[3]) if len(sys.argv) > 3 else 1000

    print("1/4 Reading website names in the training dataset ...")
    df = pd.read_csv(DATA, usecols=["URL"], encoding_errors="replace")
    seen = set(df["URL"].map(get_host))
    seen.discard("")
    print(f"    {len(seen):,} website names to leave out")

    print("2/4 Reading the phishing feed (as text only) ...")
    raw = [l.strip() for l in feed_path.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]
    phish, skipped_seen = [], 0
    for url in dict.fromkeys(raw):           # remove exact duplicates, keep order
        host = get_host(url)
        if not host:
            continue
        if host in seen:
            skipped_seen += 1
            continue
        phish.append(url)
    print(f"    {len(raw)} links in feed, {skipped_seen} already in the dataset, {len(phish)} tested")

    print("3/4 Reading the top-sites list ...")
    with zipfile.ZipFile(tranco_path) as z:
        name = [n for n in z.namelist() if n.endswith(".csv")][0]
        rows = csv.reader(io.TextIOWrapper(z.open(name), encoding="utf-8"))
        real, skipped_real = [], 0
        for rank, domain in rows:
            host = get_host(domain)
            if not host or host in seen:
                skipped_real += 1
                continue
            real.append((int(rank), "https://" + domain + "/"))
            if len(real) >= n_real:
                break
    print(f"    took the top {len(real)} real sites not in the dataset (skipped {skipped_real} that were)")

    print("4/4 Checking every link ...")
    t0 = time.time()

    def run(urls):
        out = []
        for u in urls:
            r = analyze(u)
            if r.get("ok"):
                out.append({"url": u, "verdict": r["verdict"], "risk": r["risk"],
                            "ml": r["ml_score"], "rules": r["rule_score"],
                            "owner": r["owner"], "trusted": r["trusted"],
                            "flags": [f["title"] for f in r["flags"]][:3]})
        return out

    pr = run(phish)
    rr = run([u for _, u in real])
    secs = round(time.time() - t0, 1)

    pv, rv = Counter(x["verdict"] for x in pr), Counter(x["verdict"] for x in rr)
    n_p, n_r = len(pr), len(rr)
    caught = pv["Likely phishing"]
    warned = caught + pv["Suspicious"]
    false_alarm_strict = rv["Likely phishing"]
    false_alarm_any = false_alarm_strict + rv["Suspicious"]
    real_trusted = sum(1 for x in rr if x["trusted"])
    real_untrusted = [x for x in rr if not x["trusted"]]
    fa_untrusted = sum(1 for x in real_untrusted if x["verdict"] != "Looks safe")

    pct = lambda a, b: round(100 * a / b, 1) if b else 0.0
    result = {
        "date": time.strftime("%Y-%m-%d"),
        "phishing_source": "OpenPhish community feed (openphish.com/feed.txt)",
        "real_source": "Tranco top sites list (tranco-list.eu), tested as https://<site>/",
        "left_out_because_in_training_data": {"phishing": skipped_seen, "real": skipped_real},
        "phishing_tested": n_p,
        "phishing_verdicts": dict(pv),
        "caught_pct": pct(caught, n_p),
        "warned_pct": pct(warned, n_p),
        "missed": n_p - warned,
        "real_tested": n_r,
        "real_verdicts": dict(rv),
        "false_alarm_phishing_pct": pct(false_alarm_strict, n_r),
        "false_alarm_any_warning_pct": pct(false_alarm_any, n_r),
        "real_on_official_list": real_trusted,
        "false_alarm_any_warning_pct_not_on_official_list": pct(fa_untrusted, len(real_untrusted)),
        "thresholds": {"safe_below": SAFE_LIMIT, "phishing_from": PHISHING_LIMIT},
        "seconds": secs,
        "examples_missed": [x for x in pr if x["verdict"] == "Looks safe"][:15],
        "examples_false_alarm": [x for x in rr if x["verdict"] == "Likely phishing"][:15],
    }
    OUT.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    print()
    print(f"Phishing links tested: {n_p}  ->  {dict(pv)}")
    print(f"  Caught (Likely phishing): {result['caught_pct']}%   Warned (phishing or suspicious): {result['warned_pct']}%")
    print(f"Real sites tested: {n_r}  ->  {dict(rv)}")
    print(f"  Wrongly called phishing: {result['false_alarm_phishing_pct']}%   Any warning: {result['false_alarm_any_warning_pct']}%")
    print(f"  ({real_trusted} real sites were on our official list; any-warning rate on the rest: "
          f"{result['false_alarm_any_warning_pct_not_on_official_list']}%)")
    print(f"Saved to {OUT}  ({secs}s)")


if __name__ == "__main__":
    main()
