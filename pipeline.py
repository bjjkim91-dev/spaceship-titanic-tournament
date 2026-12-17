"""
Spaceship Titanic, the tournament pipeline: features, four models, hard vote, tiebreaker.

    python pipeline.py            # needs data/train.csv and data/test.csv (see data/README.md)
    python pipeline.py --screen   # also run the 11-model screening with 5-fold CV

The final submission that won the tournament (Kaggle 0.81529) was a hard vote of four models,
two tuned CatBoosts and two default LightGBMs, with a fifth CatBoost trained on a different
feature set breaking the 2-2 ties. Model parameters below are the ones from the tournament deck.

Writes:
    results/submission_final.csv      four-model hard vote with the tiebreaker (the tournament submission)
    results/submission_hardvote.csv   four-model hard vote, ties count as transported
    results/member_cv.csv             5-fold CV accuracy of each member model, for reference
    results/screening_cv.csv          with --screen: 5-fold CV accuracy of eleven classifiers
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold, cross_val_predict, cross_val_score

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"


# --------------------------------------------------------------------------- features
def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Row-level features. Every nullable column gets a value plus an *_imputed / *_null flag."""
    out = df.copy()

    hp = out["HomePlanet"].replace("", pd.NA).str.upper().str.strip()
    for planet in ("EUROPA", "MARS", "EARTH"):
        out[f"homeplanet_{planet.lower()}"] = (hp == planet).astype(int)
    out["homeplanet_null"] = hp.isna().astype(int)

    out["cryosleep_int"] = (out["CryoSleep"] == True).astype(int)  # noqa: E712
    out["cryosleep_null"] = out["CryoSleep"].isna().astype(int)
    out["cryosleep_int_big"] = out["cryosleep_int"] * 1000

    dest = out["Destination"].replace("", pd.NA).str.upper().str.strip()
    out["destination_trappist"] = (dest == "TRAPPIST-1E").astype(int)
    out["destination_55cancri"] = (dest == "55 CANCRI E").astype(int)
    out["destination_pso"] = (dest == "PSO J318.5-22").astype(int)
    out["destination_null"] = dest.isna().astype(int)

    out["age_imputed"] = out["Age"].isna().astype(int)
    out["age_filled"] = out["Age"].fillna(29)

    out["vip_int"] = (out["VIP"] == True).astype(int)  # noqa: E712
    out["vip_null"] = out["VIP"].isna().astype(int)

    spend_cols = ["RoomService", "FoodCourt", "ShoppingMall", "Spa", "VRDeck"]
    for c in spend_cols:
        out[f"{c.lower()}_imputed"] = out[c].isna().astype(int)
        out[f"{c.lower()}_filled"] = out[c].fillna(0)
    out["total_spent"] = out[[f"{c.lower()}_filled" for c in spend_cols]].sum(axis=1)

    group = out["PassengerId"].str.split("_", expand=True)[0]
    out["groupsize"] = group.map(group.value_counts())

    cabin = out["Cabin"].replace("", pd.NA).str.upper().str.strip()
    out["cabin_imputed"] = cabin.isna().astype(int)
    parts = cabin.str.split("/", expand=True).reindex(columns=[0, 1, 2])
    out["cabin_deck_int"] = parts[0].map(lambda x: ord(x) - ord("A") + 1 if isinstance(x, str) and x else -999)
    out["cabin_num_filled"] = pd.to_numeric(parts[1], errors="coerce").fillna(-999)
    out["cabin_side_p"] = (parts[2] == "P").astype(int)
    out["cabin_side_s"] = (parts[2] == "S").astype(int)

    name = out["Name"].replace("", pd.NA).str.upper().str.strip()
    out["last_name"] = name.str.split(" ", n=1, expand=True).reindex(columns=[0, 1])[1]
    return out


def add_last_name_features(train: pd.DataFrame, test: pd.DataFrame, min_count: int = 5, hi: float = 0.9, lo: float = 0.1):
    """Families travel together and tend to share a fate.

    For every last name in the training set: how many passengers carry it and what share of
    them were transported. Names seen at least `min_count` times with a share at or above `hi`
    set transported_high_last_name; at or below `lo` set transported_low_last_name. Unseen names
    get the training-set average count and share so the test set has no gaps.
    """
    stats = train.groupby("last_name")["transported_int"].agg(total_count="count", total_transported="sum")
    stats["transported_perc"] = stats["total_transported"] / stats["total_count"]
    frequent = stats[stats["total_count"] >= min_count]
    hi_names = set(frequent.index[frequent["transported_perc"] >= hi])
    lo_names = set(frequent.index[frequent["transported_perc"] <= lo])
    for df in (train, test):
        m = df[["last_name"]].merge(stats, left_on="last_name", right_index=True, how="left")
        df["total_count"] = m["total_count"].fillna(stats["total_count"].mean()).values
        df["total_transported"] = m["total_transported"].fillna(stats["total_transported"].mean()).values
        df["transported_perc"] = m["transported_perc"].fillna(stats["transported_perc"].mean()).values
        df["transported_high_last_name"] = df["last_name"].isin(hi_names).astype(int)
        df["transported_low_last_name"] = df["last_name"].isin(lo_names).astype(int)
    return train, test


BASE = [
    "homeplanet_europa", "homeplanet_mars", "homeplanet_earth", "homeplanet_null",
    "cryosleep_int", "cryosleep_null",
    "destination_trappist", "destination_55cancri", "destination_pso", "destination_null",
    "age_imputed", "age_filled", "vip_int", "vip_null",
    "roomservice_filled", "foodcourt_filled", "shoppingmall_filled", "spa_filled", "vrdeck_filled", "total_spent",
    "cabin_imputed", "cabin_deck_int", "cabin_num_filled", "cabin_side_p", "cabin_side_s",
]
LASTNAME_FLAGS = ["transported_high_last_name", "transported_low_last_name"]
# Optuna's feature selection dropped age, cabin number and the cryosleep/cabin imputed flags for CatBoost
CATBOOST_20 = [f for f in BASE if f not in ("age_filled", "age_imputed", "cabin_num_filled", "cryosleep_null", "cabin_imputed")]
# The tiebreaker was trained on a different view: the last-name statistics plus the core fields
TIEBREAKER_21 = [
    "transported_perc", "total_transported", "total_spent", "cryosleep_int", "cabin_num_filled", "cabin_deck_int",
    "homeplanet_mars", "age_filled", "homeplanet_earth", "cryosleep_int_big", "homeplanet_europa", "cabin_side_s",
    "destination_55cancri", "cabin_side_p", "destination_trappist", "destination_pso", "cryosleep_null",
    "destination_null", "homeplanet_null", "vip_null", "age_imputed",
]


# --------------------------------------------------------------------------- the four members and the tiebreaker
def members():
    from catboost import CatBoostClassifier
    from lightgbm import LGBMClassifier

    return {
        "CatBoost high-mean": (CatBoostClassifier(learning_rate=0.03967, n_estimators=713, max_depth=7, colsample_bylevel=0.994,
                                                  l2_leaf_reg=6.02728, random_strength=1.65758, bootstrap_type="MVS", verbose=0, random_state=42), CATBOOST_20),
        "CatBoost low-std": (CatBoostClassifier(learning_rate=0.04401, n_estimators=714, max_depth=7, colsample_bylevel=0.9128,
                                                l2_leaf_reg=5.81751, random_strength=1.8533, bootstrap_type="MVS", verbose=0, random_state=42), CATBOOST_20),
        "LightGBM default": (LGBMClassifier(random_state=42, verbosity=-1), BASE),
        "LightGBM last-name": (LGBMClassifier(random_state=42, verbosity=-1), BASE + LASTNAME_FLAGS),
    }


def tiebreaker():
    from catboost import CatBoostClassifier

    return CatBoostClassifier(learning_rate=0.03384, n_estimators=300, max_depth=6, colsample_bylevel=0.7806, l2_leaf_reg=1.5986,
                              random_strength=1.9684, bootstrap_type="MVS", loss_function="Logloss", verbose=0, random_state=42), TIEBREAKER_21


def screening_zoo():
    from catboost import CatBoostClassifier
    from lightgbm import LGBMClassifier
    from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.naive_bayes import GaussianNB
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.neural_network import MLPClassifier
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.svm import SVC
    from sklearn.tree import DecisionTreeClassifier
    from xgboost import XGBClassifier

    scaled = lambda m: make_pipeline(StandardScaler(), m)  # noqa: E731
    return {
        "CatBoost": CatBoostClassifier(verbose=0, random_state=42), "XGBoost": XGBClassifier(random_state=42, verbosity=0),
        "LightGBM": LGBMClassifier(random_state=42, verbosity=-1), "Random Forest": RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=-1),
        "Gradient Boosting": GradientBoostingClassifier(random_state=42), "Logistic Regression": scaled(LogisticRegression(max_iter=2000)),
        "SVC": scaled(SVC()), "KNN": scaled(KNeighborsClassifier()), "Neural Network": scaled(MLPClassifier(max_iter=500, random_state=42)),
        "Decision Tree": DecisionTreeClassifier(random_state=42), "Naive Bayes": GaussianNB(),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--screen", action="store_true", help="also cross-validate eleven classifiers")
    args = ap.parse_args()
    RESULTS.mkdir(exist_ok=True)

    train = pd.read_csv(DATA / "train.csv")
    test = pd.read_csv(DATA / "test.csv")
    train["transported_int"] = (train["Transported"] == True).astype(int)  # noqa: E712
    train, test = add_last_name_features(add_features(train), add_features(test))
    y = train["transported_int"]
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    if args.screen:
        rows = []
        for name, model in screening_zoo().items():
            s = cross_val_score(model, train[BASE], y, cv=cv, scoring="accuracy")
            rows.append({"model": name, "cv_accuracy": round(s.mean(), 4), "cv_std": round(s.std(), 4)})
            print(f"screen  {name:20s} {s.mean():.4f} +/- {s.std():.4f}")
        pd.DataFrame(rows).sort_values("cv_accuracy", ascending=False).to_csv(RESULTS / "screening_cv.csv", index=False)

    # 1. the four members: CV for reference, then fit on everything and predict the test set
    votes, rows, oof = {}, [], {}
    for name, (model, cols) in members().items():
        oof[name] = cross_val_predict(model, train[cols], y, cv=cv)
        acc = (oof[name] == y).mean()
        rows.append({"model": name, "features": len(cols), "cv_accuracy": round(acc, 4)})
        print(f"member  {name:20s} {len(cols):2d} features  cv {acc:.4f}")
        model.fit(train[cols], y)
        votes[name] = model.predict(test[cols]).astype(int)
    pd.DataFrame(rows).to_csv(RESULTS / "member_cv.csv", index=False)

    # 2. hard vote of four; a 2-2 tie counts as transported
    total = sum(votes.values())
    hard = (total >= 2).astype(bool)
    pd.DataFrame({"PassengerId": test["PassengerId"], "Transported": hard}).to_csv(RESULTS / "submission_hardvote.csv", index=False)

    # 3. the tiebreaker decides the 2-2 rows
    tb_model, tb_cols = tiebreaker()
    tb_oof = cross_val_predict(tb_model, train[tb_cols], y, cv=cv)
    tb_model.fit(train[tb_cols], y)
    tb_pred = tb_model.predict(test[tb_cols]).astype(int)
    final = np.where(total == 2, tb_pred, (total > 2).astype(int)).astype(bool)
    pd.DataFrame({"PassengerId": test["PassengerId"], "Transported": final}).to_csv(RESULTS / "submission_final.csv", index=False)

    oof_total = sum(oof.values())
    oof_hard = (oof_total >= 2).astype(int)
    oof_final = np.where(oof_total == 2, tb_oof, (oof_total > 2).astype(int))
    print(f"\ntiebreaker alone        cv {(tb_oof == y).mean():.4f}")
    print(f"hard vote of four       cv {(oof_hard == y).mean():.4f}   ties in test set: {(total == 2).sum()}")
    print(f"hard vote + tiebreaker  cv {(oof_final == y).mean():.4f}   (tournament submission: Kaggle 0.81529)")
    print(f"\nwrote {RESULTS}")


if __name__ == "__main__":
    main()
