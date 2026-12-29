"""Generate deterministic, fictional fintech users, KYC outcomes and transactions."""
import argparse
import csv
import random
from datetime import date, timedelta
from pathlib import Path

START = date(2026, 12, 21)
END = date(2027, 3, 22)  # exclusive simulated cutoff
CHANNELS = ("Organic", "Referral", "Paid", "Partner")
PRODUCTS = ("Wallet", "Payments", "Savings")
SCHEMAS = {
    "users": ("user_id", "signup_date", "channel", "product"),
    "kyc": ("user_id", "approved_date"),
    "transactions": ("transaction_id", "user_id", "transaction_date", "status", "amount_paise"),
}


def generate(output: Path, n: int = 3200, seed: int = 106) -> None:
    """Write the input contract. No personal or real financial information."""
    if n < 0:
        raise ValueError("n must be non-negative")
    rng = random.Random(seed)
    rows = {name: [] for name in SCHEMAS}
    approval = {"Organic": .80, "Referral": .89, "Paid": .62, "Partner": .74}
    activation = {"Wallet": .76, "Payments": .84, "Savings": .58}
    txn = 0
    for i in range(n):
        uid = f"u{i+1:06}"
        signup = START + timedelta(days=rng.randrange((END - START).days))
        channel = rng.choices(CHANNELS, weights=[34, 24, 29, 13])[0]
        product = rng.choices(PRODUCTS, weights=[44, 36, 20])[0]
        rows["users"].append((uid, signup.isoformat(), channel, product))
        if rng.random() >= approval[channel]:
            continue
        approved = signup + timedelta(days=rng.choices(range(0, 11), weights=[15,21,18,12,9,7,5,4,3,2,1])[0])
        if approved >= END:
            continue
        rows["kyc"].append((uid, approved.isoformat()))
        if rng.random() >= activation[product]:
            continue
        first = approved + timedelta(days=rng.randint(0, 9))
        if first >= END:
            continue
        active_until = first + timedelta(days=rng.choices([5, 15, 35, 90], [27, 24, 25, 24])[0])
        day = first
        while day < min(END, active_until):
            if day == first or rng.random() < {"Wallet": .29, "Payments": .35, "Savings": .13}[product]:
                txn += 1
                status = "failed" if rng.random() < .07 else "success"
                amount = rng.randint(100, 10000) * 100
                rows["transactions"].append((f"t{txn:07}", uid, day.isoformat(), status, amount))
            day += timedelta(days=1)
    output.mkdir(parents=True, exist_ok=True)
    for name, columns in SCHEMAS.items():
        with (output / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(columns)
            writer.writerows(rows[name])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("data/raw"))
    parser.add_argument("--users", type=int, default=3200)
    parser.add_argument("--seed", type=int, default=106)
    args = parser.parse_args()
    generate(args.output, args.users, args.seed)
