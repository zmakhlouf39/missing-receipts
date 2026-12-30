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

TEXT = {
    "en": {"open": "Hello,\n\nCould you please send me the following?\n",
"close": "\nA phone photo is fine. Thank you!",
           "money": "${}", "MISSING": "the receipt", "INCOMPLETE": "a receipt that also shows: ",
           "vendor": "seller's name", "gst_number": "seller's GST/HST number", "tax": "tax details",
           "buyer": "your business name", "terms": "payment terms", "items":
"what was bought"},

    "fr": {"open": "Bonjour,\n\nPourriez-vous m'envoyer les éléments suivants?\n",
           "close": "\nUne photo prise avec votre téléphone suffit. Merci !",
           "money": "{} $", "MISSING": "le reçu", "INCOMPLETE": "un reçu qui indique aussi : ",
           "vendor": "nom du vendeur", "gst_number": "numéro de TPS/TVH du vendeur", 
           "tax": "détails de la taxe", 
           "buyer": "nom de votre entreprise", 
           "terms": "modalités de paiement", 
           "items": "ce qui a été acheté"},
}

def money(amount, lang):
    number = f"{abs(amount):.2f}"
    return TEXT[lang]["money"].format(number.replace(".", ",") if lang == "fr" else number)

def request(pairs, lang):
    text, lines = TEXT[lang], []
    for pay, rec in pairs:
        kind = status(pay, rec)
        if kind in ("MISSING", "INCOMPLETE"):
            details = ", ".join(text[field] for field in gaps(rec)) if rec else ""
            lines.append(f"- {pay['date']}, {pay['vendor']}, {money(pay['amount'], lang)}: {text[kind]}{details}")
    return "\n".join([text["open"], *lines, text["close"]]) if lines else ""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bank")
    parser.add_argument("receipts")
    parser.add_argument("--lang", choices=TEXT, default="en")
    args = parser.parse_args()
    payments = [row for row in load(args.bank) if row["amount"] < 0]
    if not payments:
        raise ValueError(f"{args.bank}: no payments found. Money out must be negative, like -42.10")
    pairs, extra = match(payments, load(args.receipts))
    for pay, rec in pairs:
        print(f"{status(pay, rec):<11}{pay['date']} {money(pay['amount'], 'en'):>10} {pay['vendor']}")
    for rec in extra:
        print(f"{'NO PAYMENT':<11}{rec['date']} {money(rec['amount'], 'en'):>10} {rec['vendor']}")
    print("\n" + (request(pairs, args.lang) or "Nothing to ask for."))

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f"Error: {error}")