# Data

The data is Kaggle's Spaceship Titanic competition set, which Kaggle does not allow redistributing, so it is not in this repo.

```bash
pip install kaggle                                   # and put your API token in ~/.kaggle/kaggle.json
kaggle competitions download -c spaceship-titanic -p data
unzip data/spaceship-titanic.zip -d data
```

That gives `data/train.csv` (8,693 passengers with the `Transported` label) and `data/test.csv` (4,277 without). Both are ignored by git.
