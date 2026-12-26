import pandas as pd


def validate_dataset(df: pd.DataFrame) -> None:
    required = {"id", "label", "attack_cat"}
    missing = required.difference(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    if df.empty:
        raise ValueError("Dataset is empty")

    if df.isna().any().any():
        raise ValueError("Dataset contains missing values")

    if not df["label"].isin([0, 1]).all():
        raise ValueError("Invalid classification labels")

    if not df["id"].is_unique:
        raise ValueError("Duplicate record identifiers")


def count_duplicates(df: pd.DataFrame) -> int:
    features = df.drop(columns=["id", "label", "attack_cat"])
    return int(features.duplicated().sum())


def count_overlap(train: pd.DataFrame, test: pd.DataFrame) -> int:
    features = train.columns.drop(["id", "label", "attack_cat"])

    matches = test.merge(
        train[features].drop_duplicates(),
        on=list(features),
        how="inner",
    )

    return len(matches)
