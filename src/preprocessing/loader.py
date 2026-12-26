from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "raw"


def load_splits() -> tuple[pd.DataFrame, pd.DataFrame]:
    train = pd.read_csv(DATA_DIR / "UNSW_NB15_training-set.csv")
    test = pd.read_csv(DATA_DIR / "UNSW_NB15_testing-set.csv")

    return train, test
