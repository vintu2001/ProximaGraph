import argparse
import json
import csv
import random
import uuid
from datetime import datetime

import numpy as np
from faker import Faker

fake = Faker()

INTERESTS = [
    "technology", "music", "sports", "art", "gaming",
    "travel", "food", "science", "finance", "fashion",
]

INTERACTION_TYPES = ["follow", "like", "comment", "share", "message"]


def generate_users(num_users: int, seed: int) -> list:
    Faker.seed(seed)
    random.seed(seed)
    np.random.seed(seed)

    users = []
    for _ in range(num_users):
        follower_count = int(np.random.exponential(scale=200))
        follower_count = min(follower_count, 10000)
        user = {
            "user_id": str(uuid.uuid4()),
            "name": fake.name(),
            "email": fake.email(),
            "bio": " ".join(fake.sentences(nb=random.randint(2, 4))),
            "location": f"{fake.city()}, {fake.country()}",
            "interests": random.sample(INTERESTS, k=random.randint(1, 4)),
            "age": random.randint(18, 65),
            "joined_at": fake.date_time_between(
                start_date="-5y", end_date="now"
            ).isoformat(),
            "follower_count": follower_count,
            "is_verified": random.random() < 0.05,
        }
        users.append(user)

    return users


def generate_interactions(users: list, seed: int) -> list:
    random.seed(seed + 1)
    np.random.seed(seed + 1)

    user_ids = [u["user_id"] for u in users]
    num_users = len(user_ids)
    target_edges = num_users * 50

    seen = set()
    interactions = []

    while len(interactions) < target_edges:
        idx1 = random.randint(0, num_users - 1)
        idx2 = random.randint(0, num_users - 1)
        if idx1 == idx2:
            continue
        pair = (idx1, idx2)
        if pair in seen:
            continue
        seen.add(pair)
        interactions.append((
            user_ids[idx1],
            user_ids[idx2],
            round(random.uniform(0.1, 1.0), 4),
            random.choice(INTERACTION_TYPES),
        ))

    return interactions


def validate(users: list, interactions: list) -> None:
    user_ids = [u["user_id"] for u in users]
    assert len(user_ids) == len(set(user_ids)), "Duplicate user IDs detected"
    assert all(u["name"] for u in users), "Null name found"
    assert all(0.1 <= row[2] <= 1.0 for row in interactions), "Weight out of [0.1, 1.0] range"
    print(f"Validation passed: {len(users)} users, {len(interactions)} interactions")


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic ProximaGraph data")
    parser.add_argument("--users", type=int, default=1000000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--validate", action="store_true")
    args = parser.parse_args()

    import os
    os.makedirs("../data", exist_ok=True)

    print(f"Generating {args.users} users...")
    users = generate_users(args.users, args.seed)

    print("Writing data/users.json...")
    with open("../data/users.json", "w") as f:
        json.dump(users, f)

    print("Generating interactions...")
    interactions = generate_interactions(users, args.seed)

    print("Writing data/interactions.csv...")
    with open("../data/interactions.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["user_id_1", "user_id_2", "interaction_weight", "interaction_type"])
        writer.writerows(interactions)

    if args.validate:
        validate(users, interactions)

    print("Done.")


if __name__ == "__main__":
    main()
