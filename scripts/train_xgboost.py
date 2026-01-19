import random
import numpy as np
import pandas as pd
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score

ALS_EMBEDDINGS_PATH = "../data/processed/als_embeddings.parquet"
USER_FEATURES_PATH = "../data/processed/user_features.parquet"
INTERACTIONS_PATH = "../data/interactions.csv"
MODEL_OUTPUT_PATH = "../models/xgb_model.json"
SEED = 42


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)


def load_data():
    als_df = pd.read_parquet(ALS_EMBEDDINGS_PATH)
    user_df = pd.read_parquet(USER_FEATURES_PATH)
    interactions_df = pd.read_csv(INTERACTIONS_PATH)
    return als_df, user_df, interactions_df


def build_als_lookup(als_df: pd.DataFrame) -> dict:
    return {row["user_id"]: np.array(row["features"]) for _, row in als_df.iterrows()}


def build_user_lookup(user_df: pd.DataFrame) -> dict:
    return {row["user_id"]: row.to_dict() for _, row in user_df.iterrows()}


def build_feature_vector(uid1: str, uid2: str, user_lookup: dict, als_lookup: dict) -> list:
    u1 = user_lookup.get(uid1, {})
    u2 = user_lookup.get(uid2, {})
    emb1 = als_lookup.get(uid1)
    emb2 = als_lookup.get(uid2)

    als_sim = cosine_similarity(emb1, emb2) if emb1 is not None and emb2 is not None else 0.0
    cluster_match = int(u1.get("cluster_id", -1) == u2.get("cluster_id", -2))

    interests1 = set(u1.get("interests", []))
    interests2 = set(u2.get("interests", []))
    interest_overlap = len(interests1 & interests2)

    fc1 = max(u1.get("follower_count", 1), 1)
    fc2 = max(u2.get("follower_count", 1), 1)
    fc_ratio = min(fc1, fc2) / max(fc1, fc2)

    loc_match = int(u1.get("location", "") == u2.get("location", ""))
    age_delta = abs(u1.get("age", 30) - u2.get("age", 30))

    return [als_sim, cluster_match, interest_overlap, fc_ratio, loc_match, age_delta]


def build_dataset(interactions_df: pd.DataFrame, user_lookup: dict, als_lookup: dict):
    random.seed(SEED)
    np.random.seed(SEED)

    all_ids = list(user_lookup.keys())
    positive_pairs = interactions_df[interactions_df["interaction_weight"] >= 0.5]

    positives = []
    for _, row in positive_pairs.iterrows():
        fv = build_feature_vector(row["user_id_1"], row["user_id_2"], user_lookup, als_lookup)
        positives.append((fv, 1))

    interacted = set(zip(interactions_df["user_id_1"], interactions_df["user_id_2"]))
    negatives = []
    while len(negatives) < len(positives):
        u1 = random.choice(all_ids)
        u2 = random.choice(all_ids)
        if u1 == u2 or (u1, u2) in interacted:
            continue
        fv = build_feature_vector(u1, u2, user_lookup, als_lookup)
        negatives.append((fv, 0))

    all_samples = positives + negatives
    random.shuffle(all_samples)

    X = np.array([s[0] for s in all_samples])
    y = np.array([s[1] for s in all_samples])
    return X, y


def train_model(X_train, y_train, X_val, y_val):
    model = XGBClassifier(
        objective="binary:logistic",
        n_estimators=300,
        max_depth=6,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        eval_metric="auc",
        random_state=SEED,
    )
    model.fit(X_train, y_train, eval_set=[(X_val, y_val)], verbose=50)
    return model


def main():
    print("Loading data...")
    als_df, user_df, interactions_df = load_data()

    user_lookup = build_user_lookup(user_df)
    als_lookup = build_als_lookup(als_df)

    print("Building training dataset...")
    X, y = build_dataset(interactions_df, user_lookup, als_lookup)

    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.2, random_state=SEED
    )

    print("Training XGBoost model...")
    model = train_model(X_train, y_train, X_val, y_val)

    val_preds = model.predict_proba(X_val)[:, 1]
    auc = roc_auc_score(y_val, val_preds)
    print(f"Validation AUC: {auc:.4f}")

    model.get_booster().save_model(MODEL_OUTPUT_PATH)
    print(f"Model saved to {MODEL_OUTPUT_PATH}")


if __name__ == "__main__":
    main()
