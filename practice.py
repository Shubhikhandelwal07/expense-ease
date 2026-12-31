"""Try one change without starting Streamlit or importing a statement."""

from categories import explain

CASES = [
    ("UPI / BLINKIT", "Groceries"),
    ("NEFT RENT LANDLORD", "Rent"),
    ("UPI-Pizza-Hut", "Dining"),
    ("METRO CARD", "Transport"),
    ("Current account fee", "Other"),
    ("UPI / DOMINOS / INDORE", "Dining"),
]


def main():
    matched = 0
    for description, expected in CASES:
        category, keyword = explain(description)
        matched += category == expected
        print(f"{description:26} -> {category:15} | matched: {keyword or 'no rule'}")
        if category != expected:
            print(f"  Try improving this one. Expected {expected}.")
    print(f"Practice examples matched: {matched}/{len(CASES)}")


if __name__ == "__main__":
    main()
