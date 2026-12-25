"""Compare bank payments with receipts, then write the client an exact request."""
import argparse, csv, re, sys, unicodedata
from datetime import date
from decimal import Decimal

MAX_DAYS = 5  # a card payment can reach the bank a few days after the purchase
RULES = [(0, ["vendor"]), (100, ["gst_number", "tax"]), (500, ["buyer", "terms", "items"])]