# Spaceship Titanic, tournament edition

First place in an in-class machine learning tournament on Kaggle's Spaceship Titanic problem. The task: predict which passengers were transported by a space-time anomaly, from their home planet, destination, cabin, age, spending and name. Final Kaggle score 0.81529.

The idea was simple: instead of betting on one model, test many different types, tune the best ones with Optuna, and combine them in a voting system. This page follows the same path the work took, start to finish.

## 1. First look at the data

8,693 labelled passengers, 4,277 to predict, classes evenly split. Every column except the id and the label has missing values, around 2% each. Age is roughly normal; the five spending columns are heavily right-skewed with most passengers at zero.

<img src="docs/images/eda-features-vs-transported.png" alt="Transported rate by home planet, destination, cryosleep, VIP, cabin deck and side" width="560" />

Cryosleep is the strongest single signal: almost everyone asleep was transported. Europa and cabin decks B and C lean transported; Earth and decks E and F lean the other way.

## 2. Cleaning and features

Three steps: one-hot encode the categoricals, impute the missing values, and add a flag for every imputed cell so the models can learn from missingness itself. The first pass was two SQL scripts in Postgres (`sql/`), then rebuilt in pandas.

On top of that, four engineered features: total spend across the five venues, cabin split into deck, number and side, group size from the passenger id, and a last-name signal. Families travel together and tend to share a fate, so last names with a very high or very low transported rate in the training set became two flags.

## 3. Screening eleven models

Every model trained on the same features, cross-validated five-fold, and submitted to Kaggle once. The gradient-boosted trees led: LightGBM 0.8015, CatBoost 0.8013, then a neural net, gradient boosting and XGBoost close behind, down to Naive Bayes at 0.7232.

## 4. Tuning with Optuna

The best family was tuned with Optuna. Each trial picks hyperparameters and a subset of features, and is scored on mean cross-validated accuracy minus half the fold spread, so a model that is stable across folds beats one that got a lucky split. 500 trials for LightGBM and XGBoost, 100 for CatBoost; every trial is in `results/`.

<img src="docs/images/optuna-history.png" alt="Optuna optimisation history over 500 trials" width="420" /> <img src="docs/images/optuna-param-importance.png" alt="Hyperparameter importances: max depth, bootstrap type, learning rate" width="460" />

Two findings: CatBoost did better without age, cabin number and the imputed flags, and tuning gave LightGBM nothing over its defaults.

## 5. The vote

Four models went into a majority vote: a CatBoost tuned for the highest mean, a CatBoost tuned for the lowest fold variance, a default LightGBM, and a LightGBM with the last-name flags. Each scored between 0.8092 and 0.8099 on Kaggle alone. Together, 0.81482.

<img src="docs/images/member-metrics.png" alt="Precision, recall and accuracy per voting model and for the vote, on a validation split" width="720" />

<img src="docs/images/member-confusion.png" alt="Confusion counts per voting model and for the vote" width="720" />

Checking individual passengers showed the weak spot: a 2-2 split was settled by a fixed rule, always transported.

## 6. The tiebreaker

A fifth CatBoost, trained on a different view of the features with the last-name statistics in front, decides only the 2-2 ties. Final Kaggle score 0.81529.

<img src="docs/images/tiebreaker-importance.png" alt="Tiebreaker feature importance" width="420" />

## 7. Results

Kaggle leaderboard scores, best to worst:

![Kaggle leaderboard score, best to worst](docs/images/leaderboard-ranking.png)

## Run it

Get `train.csv` and `test.csv` from Kaggle into `data/` (see `data/README.md`), then:

```bash
pip install -r requirements.txt
python pipeline.py              # features, the four models, the vote, the tiebreaker, submission
python pipeline.py --screen     # also the eleven-model screening
python tune.py --model catboost # the Optuna search
```

## What is here

| Path | What |
|---|---|
| `pipeline.py` | The tournament pipeline in one script |
| `tune.py` | The Optuna search with feature selection |
| `sql/` | The SQL scripts the data cleaning started with |
| `results/` | The three Optuna studies |
| `docs/presentation.pptx` | The deck presented at the tournament |
