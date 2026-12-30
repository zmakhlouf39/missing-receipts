# Missing receipt finder

A small Python tool that compares bank payments with receipts, finds what is missing, and writes the message to the client in English or French.

**Status: version 1 works.** I built this myself to learn more about Canadian bookkeeping.

## The problem

The bank shows that money left. Only the receipt shows what was bought.
Every month, someone compares two lists by hand to find the missing receipts, then writes to the client to ask for them.

## What it does

- Pairs each bank payment with one receipt, and never uses the same receipt twice
- Checks that each receipt shows the details needed for its amount
- Writes a message that lists exactly what to send
- Shows receipts that have no bank payment

## Try it

You need Python 3.9 or newer. There is nothing else to install.

```
git clone https://github.com/zmakhlouf39/missing-receipts.git
cd missing-receipts
python receipts.py bank.csv receipts.csv
```

For the message in French:

```
python receipts.py bank.csv receipts.csv --lang fr
```

On Mac or Linux, you may need to type `python3` instead of `python`.

## Example

This is the result with the sample files in this repo:

```
MISSING    2026-01-08     $42.10 OFFICE SHOP #114
OK         2026-01-09     $86.25 CAFE MONTREAL SUPPLY
INCOMPLETE 2026-01-14   $1130.00 TOOL BARN 0042
OK         2026-01-16    $226.00 PRINT PLUS
OK         2026-01-20     $18.40 SQ *BLUE DOOR
MISSING    2026-01-20     $18.40 SQ *BLUE DOOR
CHECK      2026-01-23     $64.00 9482 ONTARIO INC
NO PAYMENT 2026-01-25     $12.75 Corner Market

Hello,

Could you please send me the following?

- 2026-01-08, OFFICE SHOP #114, $42.10: the receipt
- 2026-01-14, TOOL BARN 0042, $1130.00: a receipt that also shows: payment terms
- 2026-01-20, SQ *BLUE DOOR, $18.40: the receipt

A phone photo is fine. Thank you!
```

## What each result means

| Result | Meaning |
|---|---|
| `OK` | A receipt matches and has the details it needs |
| `MISSING` | No receipt fits this payment |
| `INCOMPLETE` | A receipt fits, but some details are missing |
| `CHECK` | The amount and date fit, but the shop names are different, so a person should look |
| `NO PAYMENT` | There is a receipt, but no bank payment for it |

Only `MISSING` and `INCOMPLETE` go into the message to the client.

## How it matches

1. The amounts must be exactly the same.
2. The receipt must be dated the same day as the payment, or up to 5 days before.
3. Receipts that share a word with the bank's shop name are matched first. Accents, capitals and numbers are ignored, so `CAFE MONTREAL SUPPLY` matches `Café Montréal Supply`.
4. If no name matches, the tool tries again with only the amount and date.

## What a receipt must show

Bigger purchases need more details. The levels follow the Canada Revenue Agency's [GST/HST invoice table](https://www.canada.ca/en/revenue-agency/services/forms-publications/publications/rc4022/general-information-gst-hst-registrants.html).

| Receipt amount | Details the tool looks for |
|---|---|
| Under $100 | Seller's name |
| $100 or more | The above, plus the seller's GST/HST number and tax details |
| $500 or more | All of the above, plus the buyer's name, payment terms and what was bought |

## Use your own files

Both files are CSV, which Excel can save. Dates look like `2026-01-08`.

**Bank file:** `date, vendor, amount`. Money out is negative, like `-42.10`. Money in is ignored.

**Receipts file:** `date, vendor, amount, gst_number, tax, buyer, terms, items`. Amounts are positive. Leave a box empty if the receipt doesn't show that detail.

If a date or amount can't be read, the tool stops and tells you which line to fix.

## Limits

- It doesn't read photos of receipts. The details are typed into the CSV.
- It doesn't send the message. You copy it, check it and send it.
- It can't match one payment to several receipts.
- Bank fees show as `MISSING`, so remove them from the bank file first.
- It checks that details are there, not that they are correct.
- It is not tax advice.

## Next

- [ ] Skip bank fees
- [ ] Save the results to a file

All data in this project is made up.
