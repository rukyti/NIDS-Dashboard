# UNSW-NB15 data quality checks

25 December 2026 · [Kaggle dataset](https://www.kaggle.com/datasets/mrwellsdavid/unsw-nb15)

An initial comparison identified an exact match across all 42 model input fields for **10,279 of the 175,341 rows (5.86%)** in the larger partition against the smaller partition. The proportion of rows in the 82,332-row partition that also appear in the larger partition has not yet been calculated.

## Identifying the partitions

In the Kaggle download, the file named as the test set contains more rows than the file named as the training set. Since filenames were altered during the review, the table below refers to each file by its row count.

The intended setup is to train on the larger partition and test on the smaller one, in line with the class totals published in [Table 3](https://www.nature.com/articles/s41598-026-51074-0). However, matching totals do not prove that these files contain the same rows as the original release. The local file assignments will be verified before training a model.

| Measure | Larger partition | Smaller partition |
| --- | ---: | ---: |
| Number of rows | 175,341 | 82,332 |
| Number of columns | 45 | 45 |
| Distinct IDs | 175,341 | 82,332 |
| Missing values reported by pandas | 0 | 0 |
| Normal rows | 56,000 | 37,000 |
| Attack rows | 119,341 | 45,332 |
| Duplicate rows, ignoring only `id` | 67,601 | 26,387 |
| Distinct input combinations | 101,040 | 53,946 |
| Repeated input rows | 74,301 (42.38%) | 28,386 (34.48%) |

## Interpreting duplicate counts

For the first duplicate check, only `id` was left out of the comparison. As a result, both `label` and `attack_cat` needed to match. The second check omitted `id`, `label` and `attack_cat`, comparing only the fields used as model inputs. In both cases, the count includes every occurrence beyond the first within that partition.

More duplicates appear when annotations are excluded, which means some rows with identical inputs have differing annotations. Before choosing a deduplication strategy, further checks will determine whether those differences involve the binary label, the attack category or both.

## Reproducing the partition overlap check

Run this from the repository's root directory. It loads the two CSV files, prints each filename and its dimensions, then checks matches in both directions. The reference input keys are deduplicated first, so each source row can match no more than once.

```python
from pathlib import Path

import pandas as pd

splits = {}

for path in sorted(Path("data/raw").glob("UNSW_NB15_*.csv")):
    frame = pd.read_csv(path)
    print(path.name, frame.shape)

    if len(frame) in splits:
        raise ValueError("Two files have the same row count")

    splits[len(frame)] = frame

if set(splits) != {175341, 82332}:
    raise ValueError("Check the input files and partition sizes")

large, small = splits[175341], splits[82332]

features = large.columns.drop(["id", "attack_cat", "label"]).tolist()

if len(features) != 42 or not large.columns.equals(small.columns):
    raise ValueError("Unexpected feature count or column mismatch")

for direction, source, reference in [
    ("Larger to smaller", large, small),
    ("Smaller to larger", small, large),
]:
    keys = reference[features].drop_duplicates()
    matches = source[features].merge(
        keys, on=features, how="inner", validate="m:1"
    )
    print(
        f"{direction}: {len(matches):,} of {len(source):,} matched "
        f"({len(matches) / len(source):.2%})"
    )
```

## Considerations for evaluation

Shared input values do not, by themselves, demonstrate data leakage. The original partitions will be retained for the primary evaluation.

As an additional robustness check, model performance will be measured on test rows whose input combinations do not occur in the training set. These results will be presented alongside the full test results, including the filtered subset's size and class distribution.

For SHAP and LIME analyses, the number of unique input combinations represented in the explanation sample will also be documented.

## Outstanding checks

- [ ] Confirm the training and testing partition assignments.
- [ ] Calculate the proportion of testing rows matching training inputs.
- [ ] Investigate identical inputs with conflicting binary labels.
- [ ] Investigate identical inputs with conflicting attack categories.
- [ ] Record the size and class distribution of the non-overlapping test subset.