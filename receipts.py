"""Compare bank payments with receipts, then write the client an exact request."""
import argparse, csv, re, sys, unicodedata
from datetime import date
from decimal import Decimal

MAX_DAYS = 5  # a card payment can reach the bank a few days after the purchase
RULES = [(0, ["vendor"]), (100, ["gst_number", "tax"]), (500, ["buyer", "terms", "items"])]

def words(name):
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return set(re.findall(r"[a-z]{3,}", plain.lower()))

def load(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                rows.append(row | {"date": date.fromisoformat(row["date"]),
                                   "amount": Decimal(row["amount"]),
                                   "words": words(row["vendor"])})
            except (KeyError, TypeError, ValueError, ArithmeticError):
                raise ValueError(f"{path}, line {reader.line_num}: need a vendor column, "
                                    "a date like 2026-01-08 and an amount like 42.10")
    return sorted(rows, key=lambda row: row["date"])

def match(payments, receipts):
    free, found = list(receipts), {}
    for need_same_name in (True, False):
        for i, pay in enumerate(payments):
            for rec in free:
                if (i not in found and rec["amount"] == -pay["amount"]
                        and 0 <= (pay["date"] - rec["date"]).days <= MAX_DAYS
                        and (pay["words"] & rec["words"] or not need_same_name)):
                    found[i] = rec
                    free.remove(rec)
                    break
    return [(pay, found.get(i)) for i, pay in enumerate(payments)], free

def gaps(rec):
    return [field for minimum, fields in RULES if rec["amount"] >= minimum
            for field in fields if not (rec.get(field) or "").strip()]


def status(pay, rec):
    if rec is None:
        return "MISSING"
    if gaps(rec):
        return "INCOMPLETE"
    return "OK" if pay["words"] & rec["words"] else "CHECK"