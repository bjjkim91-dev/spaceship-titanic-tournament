"""
Optuna tuning with feature selection, the way it was done for the tournament.

Each trial picks hyperparameters and a subset of features, scores 5-fold CV accuracy, and
is rewarded with mean - std/2 so that a stable fold-to-fold model beats a lucky one.

    python tune.py --model lgbm --trials 100
    python tune.py --model xgb --trials 500
    python tune.py --model catboost --trials 100

Writes results/optuna_<model>_results.csv with one row per trial. The three CSVs already in
results/ are the studies run for the tournament (500, 500 and 100 trials).
"""
import argparse
from pathlib import Path

import optuna
import pandas as pd
from sklearn.model_selection import cross_val_score

from pipeline import BASE_FEATURES, NAME_FEATURES, DATA, RESULTS, add_features, add_last_name_flags


def make_objective(model_name: str, x: pd.DataFrame, y: pd.Series):
    features = list(x.columns)

    def objective(trial: optuna.Trial) -> float:
        selected = [f for f in features if trial.suggest_categorical(f"use_{f}", [True, False])]
        if not selected:
            return 0.0
        if model_name == "lgbm":
            from lightgbm import LGBMClassifier
            model = LGBMClassifier(
                learning_rate=trial.suggest_float("learning_rate", 0.03, 0.08),
                n_estimators=trial.suggest_int("n_estimators", 300, 600),
                max_depth=trial.suggest_int("max_depth", 6, 9),
                num_leaves=trial.suggest_int("num_leaves", 25, 45),
                min_child_samples=trial.suggest_int("min_child_samples", 30, 60),
                subsample=trial.suggest_float("subsample", 0.7, 0.95),
                colsample_bytree=trial.suggest_float("colsample_bytree", 0.7, 0.95),
                reg_alpha=trial.suggest_float("reg_alpha", 1.0, 4.0),
                reg_lambda=trial.suggest_float("reg_lambda", 1.0, 4.0),
                verbosity=-1,
            )
        elif model_name == "xgb":
            from xgboost import XGBClassifier
            model = XGBClassifier(
                learning_rate=trial.suggest_float("learning_rate", 0.03, 0.08),
                n_estimators=trial.suggest_int("n_estimators", 300, 600),
                max_depth=trial.suggest_int("max_depth", 6, 9),
                min_child_weight=trial.suggest_int("min_child_weight", 1, 10),
                subsample=trial.suggest_float("subsample", 0.7, 0.95),
                colsample_bytree=trial.suggest_float("colsample_bytree", 0.7, 0.95),
                reg_alpha=trial.suggest_float("reg_alpha", 1.0, 4.0),
                reg_lambda=trial.suggest_float("reg_lambda", 1.0, 4.0),
                gamma=trial.suggest_float("gamma", 0, 5.0),
                eval_metric="logloss", verbosity=0,
            )
        else:
            from catboost import CatBoostClassifier
            params = dict(
                learning_rate=trial.suggest_float("learning_rate", 0.03, 0.08),
                n_estimators=trial.suggest_int("n_estimators", 300, 600),
                max_depth=trial.suggest_int("max_depth", 6, 9),
                colsample_bylevel=trial.suggest_float("colsample_bylevel", 0.7, 0.95),
                l2_leaf_reg=trial.suggest_float("l2_leaf_reg", 1.0, 4.0),
                random_strength=trial.suggest_float("random_strength", 1.0, 4.0),
                bootstrap_type=trial.suggest_categorical("bootstrap_type", ["Bayesian", "Bernoulli", "MVS"]),
                verbose=0,
            )
            if params["bootstrap_type"] == "Bayesian":
                params["bagging_temperature"] = trial.suggest_float("bagging_temperature", 0.1, 10)
            model = CatBoostClassifier(**params)

        scores = cross_val_score(model, x[selected], y, cv=5, scoring="accuracy")
        trial.set_user_attr("mean_score", scores.mean())
        trial.set_user_attr("std_score", scores.std())
        trial.set_user_attr("selected_features", selected)
        return scores.mean() - scores.std() / 2

    return objective


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=["lgbm", "xgb", "catboost"], default="lgbm")
    ap.add_argument("--trials", type=int, default=100)
    args = ap.parse_args()

    train = pd.read_csv(DATA / "train.csv")
    test = pd.read_csv(DATA / "test.csv")
    train["transported_int"] = (train["Transported"] == True).astype(int)  # noqa: E712
    train, test = add_last_name_flags(add_features(train), add_features(test))
    x, y = train[BASE_FEATURES + NAME_FEATURES], train["transported_int"]

    study = optuna.create_study(direction="maximize")
    study.optimize(make_objective(args.model, x, y), n_trials=args.trials)
    rows = [{"trial": t.number, "value": t.value, "mean_score": t.user_attrs.get("mean_score"),
             "std_score": t.user_attrs.get("std_score"),
             "selected_features": ",".join(t.user_attrs.get("selected_features", [])), **t.params} for t in study.trials]
    RESULTS.mkdir(exist_ok=True)
    out = RESULTS / f"optuna_{args.model}_results.csv"
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"best {study.best_value:.4f}  ->  {out}")


if __name__ == "__main__":
    main()
