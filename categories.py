"""Interpretable baseline for classifying synthetic statement descriptions."""

import re

EXTRA_RULES = {
    "Dining": ["pizza hut"],
}

RULES = {
    "Groceries": ["blinkit", "zepto", "bigbasket", "dmart", "instamart"],
    "Rent": ["rent", "landlord"],
    "Transport": ["uber", "ola", "irctc", "fuel", "petrol", "metro"],
    "Dining": ["zomato", "swiggy", "cafe", "restaurant"],
    "Bills & Utilities": ["electricity", "bescom", "jio", "airtel", "recharge", "gas"],
    "Investments": ["sip", "mutual", "ppf", "nps"],
    "Shopping": ["amazon", "flipkart", "myntra"],
    "Health": ["apollo", "pharmeasy", "pharmacy"],
    "Entertainment": ["netflix", "bookmyshow", "hotstar"],
    "Work Expenses": ["canva", "adobe", "figma", "coworking", "aws"],
    "Income": ["salary", "invoice", "payout", "client"],
    "UPI Transfers": ["upi", "imps", "neft"],
}
CAT_LIST = list(RULES) + ["Other"]


def normalize(text):
    """Ignore spaces, case and punctuation when matching merchant names."""
    return " ".join(re.findall(r"[^\W_]+", str(text).casefold()))


def explain(description):
    text = " " + normalize(description) + " "
    for rules in (EXTRA_RULES, RULES):
        for category, keywords in rules.items():
            if category not in CAT_LIST:
                raise ValueError(f"Unknown category: {category}")
            for word in keywords:
                token = normalize(word)
                if token and f" {token} " in text:
                    return category, word
    return "Other", None


def categorize(description):
    return explain(description)[0]
