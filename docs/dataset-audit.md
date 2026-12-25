# UNSW-NB15 data quality checks

25 December 2026 · [Kaggle distribution](https://www.kaggle.com/datasets/mrwellsdavid/unsw-nb15)

The initial inspection found **10,279 of 175,341 rows (5.86%)** with an exact match in the smaller partition across all 42 model inputs. The proportion of the 82,332-row partition matching the larger partition remains unmeasured.

## Partition identity

The Kaggle download used the testing filename for the larger partition and the training filename for the smaller one. The table identifies each partition by size because filenames changed during inspection. The intended split uses the larger partition for training and the smaller one for testing, consistent with the [published class counts in Table 3](https://www.nature.com/articles/s41598-026-51074-0). Counts alone cannot establish row-level identity with the original release. Verify the local file mapping before fitting a model.

| Check | Larger partition | Smaller partition |
| --- | ---: | ---: |
| Rows | 175,341 | 82,332 |
| Columns | 45 | 45 |
| Unique IDs | 175,341 | 82,332 |
| Missing cells detected by pandas | 0 | 0 |
| Normal records | 56,000 | 37,000 |
| Attack records | 119,341 | 45,332 |
| Repeated rows excluding only `id` | 67,601 | 26,387 |
| Distinct input combinations | 101,040 | 53,946 |
| Repeated input rows | 74,301 (42.38%) | 28,386 (34.48%) |

## How duplicates were counted

The first check excluded only `id`, so both `label` and `attack_cat` had to match. The second check excluded all three columns to compare only the inputs available to the classifiers. Both checks counted each occurrence after the first within a partition.

The higher counts in the second check indicate that some identical inputs have different annotations. Check whether the differences affect the binary label, the attack category or both before deciding how to handle repeated rows.

## Reproduce the overlap check

Run from the repository root. The script reads the two local CSVs, prints their names and counts matches in each direction. Only the reference keys are deduplicated, so each source row contributes at most one match.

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

for source, reference in [(large, small), (small, large)]:
    keys = reference[features].drop_duplicates()
    matches = source[features].merge(keys, on=features, how="inner", validate="m:1")
    print(f"{len(matches):,} of {len(source):,} matched ({len(matches) / len(source):.2%})")
```

## Evaluation implications

Matching inputs alone do not establish leakage. Preserve the original partitions for the main evaluation. As a sensitivity check, report performance on test rows whose input combinations are absent from training, alongside the full test results. Report the subset size and class balance so readers can interpret any difference. For SHAP and LIME, record how many distinct input combinations the explanation sample contains.
Data quality review of UNSW-NB15
December 25, 2026 · Kaggle dataset

An initial comparison identified an exact match, across all 42 model input fields, for 10,279 of the 175,341 rows (5.86%) in the smaller partition. The share of rows in the 82,332-row partition that also appears in the larger partition has not yet been calculated.

Identifying the partitions
In the Kaggle download, the file named as the test set contains more rows than the file named as the training set. Since filenames were altered during the review, the table below refers to each file by its row count.

The intended setup is to train on the larger partition and test on the smaller one, in line with the class totals published in Table 3. However, matching totals do not prove that these files contain the same rows as the original release. Confirm the local file assignments before training a model.

Measure	Larger partition	Smaller partition
Number of rows	175,341	82,332
Number of columns	45	45
Distinct IDs	175,341	82,332
Missing values reported by pandas	0	0
Normal rows	56,000	37,000
Attack rows	119,341	45,332
Duplicate rows, ignoring only id	67,601	26,387
Distinct input combinations	101,040	53,946
Repeated input rows	74,301 (42.38%)	28,386 (34.48%)
Interpreting duplicate counts
For the first duplicate check, only id was left out of the comparison. As a result, both label and attack_cat needed to match. The second check omitted id, label, and attack_cat, comparing only the fields used as model inputs. In both cases, the count includes every occurrence beyond the first within that partition.

More duplicates appear when annotations are excluded, which means some rows with identical inputs have differing annotations. Before choosing a deduplication strategy, determine whether those differences involve the binary label, the attack category, or both.

Reproducing the partition-overlap check
Run this from the repository’s root directory. It loads the two CSV files, prints each filename and its dimensions, then checks matches in both directions. The reference input keys are deduplicated first, so each source row can match no more than once.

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

for source, reference in [(large, small), (small, large)]:
    keys = reference[features].drop_duplicates()
    matches = source[features].merge(
        keys, on=features, how="inner", validate="m:1"
    )
    print(
        f"{len(matches):,} of {len(source):,} matched "
        f"({len(matches) / len(source):.2%})"
    )
Considerations for evaluation
Shared input values do not, by themselves, demonstrate data leakage. Keep the original partitions for the primary evaluation. As an additional robustness check, measure test performance on rows whose input combinations do not occur in the training set, and present those results alongside the full-test results. Include the filtered subset’s size and class distribution to make the comparison interpretable.

For SHAP and LIME analyses, also document how many unique input combinations are represented in the explanation sample.