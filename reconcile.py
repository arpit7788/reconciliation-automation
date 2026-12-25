"""Reconcile two inputs against a master tracker (synthetic demo)."""
import argparse, csv, os, sys

def reconcile(input_a, input_b, tracker):
    """input_a/input_b: {item_id: amount}; tracker: {item_id: {owner,email,active}}
    Returns (distribution, exceptions, summary)."""
    distribution, exceptions, seen_emails = [], [], set()
    reconciled = 0
    for item_id in sorted(set(input_a) | set(input_b)):
        if item_id not in input_b:
            exceptions.append({"item_id": item_id, "issue": "only_in_a"}); continue
        if item_id not in input_a:
            exceptions.append({"item_id": item_id, "issue": "only_in_b"}); continue
        if round(float(input_a[item_id]), 2) != round(float(input_b[item_id]), 2):
            exceptions.append({"item_id": item_id, "issue": "amount_mismatch"}); continue
        owner = tracker.get(item_id)
        if not owner or not owner.get("email"):
            exceptions.append({"item_id": item_id, "issue": "missing_owner"}); continue
        if str(owner.get("active", "")).lower() not in {"true", "yes", "1", "active"}:
            exceptions.append({"item_id": item_id, "issue": "inactive_owner"}); continue
        reconciled += 1
        email = owner["email"].strip().lower()
        if email not in seen_emails:
            seen_emails.add(email)
            distribution.append({"owner": owner.get("owner", ""), "email": email})
    summary = {"items": len(set(input_a) | set(input_b)), "reconciled": reconciled,
               "exceptions": len(exceptions), "recipients": len(distribution)}
    return distribution, exceptions, summary

def read_amounts(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return {row["item_id"]: row["amount"] for row in csv.DictReader(f)}

def read_tracker(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return {row["item_id"]: row for row in csv.DictReader(f)}

def write_outputs(out_dir, distribution, exceptions, summary):
    os.makedirs(out_dir, exist_ok=True)
    for name, rows, fields in [
        ("distribution.csv", distribution, ["owner", "email"]),
        ("exceptions.csv", exceptions, ["item_id", "issue"]),
    ]:
        with open(os.path.join(out_dir, name), "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(rows)
    with open(os.path.join(out_dir, "summary.txt"), "w", encoding="utf-8") as f:
        for key, value in summary.items():
            f.write(f"{key}: {value}\n")

DEMO_A = {"I1": "100.00", "I2": "50", "I3": "75", "I4": "20", "I5": "10"}
DEMO_B = {"I1": "100", "I2": "55", "I3": "75", "I4": "20", "I6": "10"}
DEMO_TRACKER = {
    "I1": {"owner": "Alex Example", "email": "alex@example.com", "active": "true"},
    "I3": {"owner": "Alex Example", "email": "alex@example.com", "active": "true"},
    "I4": {"owner": "Blair Example", "email": "blair@example.com", "active": "false"},
}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_a", nargs="?"); parser.add_argument("input_b", nargs="?")
    parser.add_argument("tracker", nargs="?")
    parser.add_argument("--out", default="out"); parser.add_argument("--demo", action="store_true")
    args = parser.parse_args(argv)
    if args.demo:
        a, b, tracker = DEMO_A, DEMO_B, DEMO_TRACKER
    elif args.input_a and args.input_b and args.tracker:
        a, b, tracker = read_amounts(args.input_a), read_amounts(args.input_b), read_tracker(args.tracker)
    else:
        parser.error("provide input_a, input_b, tracker CSVs, or --demo")
    distribution, exceptions, summary = reconcile(a, b, tracker)
    write_outputs(args.out, distribution, exceptions, summary)
    print(summary, distribution, exceptions)
    return 0

if __name__ == "__main__":
    sys.exit(main())
