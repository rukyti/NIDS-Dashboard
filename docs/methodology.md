
# Methodology

**Draft v0.1**, December 2026

This document describes the proposed research methodology and experimental procedures. The implementation and experiments have not yet started. Decisions marked as provisional will be reviewed following further research, pilot testing and supervisor feedback.

## 1. Research design

The project combines software development with quantitative experimental research.

The research question is:

> How do SHAP and LIME compare in feature agreement, explanation stability and generation time when explaining machine-learning-based network intrusion predictions?

The investigation consists of four experimental activities:

1. Classification performance comparison between Logistic Regression and Random Forest.
2. Feature agreement between SHAP and LIME.
3. Explanation stability under controlled input perturbations.
4. Explanation generation time.

The first activity establishes the predictive performance of the classifiers. The remaining three address the research question using the same trained Random Forest.

The intrusion detection console provides a way to demonstrate predictions and inspect explanations. It will not be used to collect the main experimental results. All experiments will run independently of the dashboard to maintain consistent conditions.

The proposed system architecture, workflow and evaluation framework are shown in Figures 1–3 of the README.

## 2. Dataset

The project will use the publicly available UNSW-NB15 dataset developed by Moustafa and Slay (2015).

The classification task is binary:

- Benign traffic.
- Malicious traffic.

The official training and testing partitions are the current candidate, subject to dataset inspection and supervisor review.

Following ethics confirmation, the dataset will be inspected to establish:

- Record counts and feature definitions.
- Class and attack category distributions.
- Numerical and categorical features.
- Missing or invalid values.
- Duplicate records within and across partitions.
- Features that may introduce data leakage.

The binary label will be used as the prediction target. Record identifiers and attack category labels will not be included as classifier inputs.

The selected dataset version, source and partition strategy will be documented before training begins.

## 3. Data preparation and preprocessing

Training and held-out test data will be separated before fitting any preprocessing transformations.

Preprocessing will include categorical encoding, missing-value handling where necessary and numerical scaling where appropriate. The exact transformations may differ between Logistic Regression and Random Forest.

Preprocessing will be fitted independently within each training fold during cross-validation and applied to the corresponding validation fold. Once model selection is complete, the final preprocessing pipeline will be fitted on the full training data.

The held-out test set will not be used to:

- Fit preprocessing transformations.
- Select features or tune hyperparameters.
- Select explanation configurations.
- Determine perturbation settings.
- Conduct development or pilot experiments.

The fitted preprocessing pipelines will be saved alongside their respective classifiers.

A mapping between original network features and transformed model inputs will be retained for explanation analysis.

These precautions address the experimental validity concerns discussed by Arp et al. (2022) and support requirements FR-01–04 and NFR-07.

### Data partitioning and model development

```mermaid
flowchart TB
    DATA["UNSW-NB15"]
    SPLIT["Data partition"]
    TRAIN["Training data"]
    TEST["Held-out test data"]
    CV["Cross-validation"]
    FOLD["Fit preprocessing and model<br/>within each training fold"]
    VAL["Evaluate on validation fold"]
    SELECT["Select model configuration"]
    FINAL["Fit final pipeline<br/>on full training data"]
    ART["Save fitted pipelines"]
    EVAL["Final evaluation"]

    DATA --> SPLIT
    SPLIT --> TRAIN
    SPLIT --> TEST
    TRAIN --> CV
    CV --> FOLD
    FOLD --> VAL
    VAL --> SELECT
    SELECT --> FINAL
    TRAIN --> FINAL
    FINAL --> ART
    ART --> EVAL
    TEST --> EVAL

    classDef head fill:#1f2937,stroke:#1f2937,color:#f9fafb
    classDef box fill:#eef2f7,stroke:#475569,color:#1f2937

    class SPLIT,ART,EVAL head
    class DATA,TRAIN,TEST,CV,FOLD,VAL,SELECT,FINAL box
```

**Figure 1.** Proposed data partitioning and model development procedure. The held-out test data is reserved for final evaluation.

## 4. Classifier training and evaluation

Two supervised machine learning classifiers will be implemented using scikit-learn.

| Classifier | Role |
|---|---|
| Logistic Regression | Classification baseline |
| Random Forest | Primary classifier and subject of the explanation experiments |

Logistic Regression provides a relatively simple baseline, while Random Forest can represent nonlinear relationships between network features (Breiman, 2001).

Hyperparameter selection will use validation data or cross-validation within the training partition. Search spaces and computational limits will be established during development.

Both classifiers will be evaluated on the same held-out test records once model selection is complete.

The primary classification metric is F1-score:

$$
F_1 = 2 \times \frac{Precision \times Recall}{Precision + Recall}
$$

Supporting metrics will include precision, recall and the confusion matrix. False positive rate may also be reported because of its relevance to intrusion detection.

Binary F1-score with malicious traffic as the positive class is the proposed primary averaging convention. This remains subject to review.

The Random Forest will remain the subject of the explanation experiments regardless of whether it outperforms Logistic Regression.

This activity addresses FR-05–07 and ER-01.

## 5. Experimental sampling

Classification performance will be measured using the full held-out test set.

The explanation experiments will use a shared sample of held-out records.

Following supervisor feedback, the original sample of 100 records will be increased. The proposed sample size is 1,000–2,000 records, subject to computational feasibility and class representation.

Reproducible stratified sampling is the current candidate. The final strategy will specify whether stratification is based on actual or predicted classes and how the sample reflects the test population.

The following information will be retained:

- Sample size.
- Random seed.
- Record identifiers.
- Actual and predicted classes.
- Predicted probabilities.
- Sampling configuration.

Pilot experiments will use training or validation records to estimate runtime and assess methodological feasibility.

The final sampling procedure and experimental settings will be fixed before accessing the held-out records for final evaluation.

The proposed sample size is a practical target rather than a statistically established minimum.

This addresses ER-02.

## 6. Explanation generation

SHAP and LIME will explain predictions from the same saved Random Forest.

The proposed implementations are:

| Method | Implementation |
|---|---|
| SHAP | TreeExplainer |
| LIME | LimeTabularExplainer |

TreeExplainer is selected because it supports tree-based models (Lundberg et al., 2020). LimeTabularExplainer provides local explanations through surrogate modelling (Ribeiro et al., 2016).

Both methods must explain the same record, classifier and target class.

Explaining the predicted-class probability is the current candidate. The selected SHAP output configuration will be checked to ensure that it corresponds to the probability output explained by LIME.

The SHAP background data and LIME training statistics will be derived from training data only.

### 6.1 Feature representation

SHAP and LIME may represent the same original feature differently.

For example, a categorical feature may correspond to several one-hot encoded model inputs. A LIME explanation may instead describe that feature using a category or numerical interval.

A common feature representation will therefore be established before comparing explanations.

The proposed approach is to:

1. Retain a mapping between transformed and original features.
2. Generate SHAP explanations using the fitted Random Forest and its transformed inputs.
3. Investigate generating LIME explanations in the original feature space using a prediction function that applies the fitted preprocessing.
4. Map both explanations to the same original feature names.
5. Rank features using their relative importance within each method.

Grouping encoded SHAP contributions by summing their signed values before ranking their absolute magnitudes is a candidate approach. Alternative aggregation conventions will be considered because they may affect the rankings.

The final mapping must be consistent across records and experiments.

### 6.2 Feature ranking

Features will be ranked by their influence on the selected model output.

Ranking by absolute attribution magnitude is the current proposal. The original signs will be retained for interpretation.

The rank correlation experiments require values for a common feature universe. LIME will therefore be investigated with all eligible features included and feature selection disabled where supported.

Omitted or unavailable attributions will not automatically be treated as zero.

Tied values will receive appropriate tied ranks for correlation calculations. A reproducible rule will be documented for ties at the top-five selection boundary.

The final ranking and mapping conventions will be established through pilot testing.

This addresses FR-15–17 and ER-03.

## 7. Experiment 1: Feature agreement

This experiment measures whether SHAP and LIME identify and rank similar influential features for the same prediction.

For each sampled record:

1. Generate the Random Forest prediction.
2. Generate SHAP and LIME explanations for the same target class.
3. Map both explanations to the common feature representation.
4. Rank the features.
5. Extract the five highest-ranked features from each method.
6. Calculate Jaccard similarity, Spearman's rank correlation and Kendall's tau.
7. Save the results.

### 7.1 Jaccard similarity

Jaccard similarity measures the overlap between two feature sets.

$$
J(A,B)=\frac{|A\cap B|}{|A\cup B|}
$$

Where A and B are the top-five feature sets from SHAP and LIME.

| Value | Interpretation |
|---|---|
| 0 | No shared features |
| 1 | Identical feature sets |
| Between 0 and 1 | Partial overlap |

Jaccard similarity does not account for feature ordering.

### 7.2 Spearman's rank correlation

Spearman's rank correlation measures the association between two feature rankings.

It is calculated as the Pearson correlation between ranked feature values.

$$
\rho_s = corr(R_{SHAP}, R_{LIME})
$$

Positive values indicate similar ordering, while negative values indicate opposing ordering. Values near zero indicate limited monotonic association.

### 7.3 Kendall's tau

Kendall's tau measures agreement between pairs of ranked features.

Kendall tau-b is proposed because it accounts for tied ranks.

Both correlation coefficients will be calculated using the same feature universe.

Undefined coefficients and failed explanations will be recorded and excluded from the relevant statistical summaries rather than replaced with arbitrary values.

Agreement between methods will not be interpreted as evidence that either method is faithful to the classifier.

This experiment addresses ER-04 and ER-05.

## 8. Experiment 2: Explanation stability

This experiment investigates whether small changes to an input record result in changes to its explanation.

The approach is motivated by research on the robustness of explanation methods (Alvarez-Melis and Jaakkola, 2018).

### 8.1 Input perturbations

Selected numerical features will be modified using controlled perturbations.

The exact features, perturbation magnitudes and modification rules remain provisional.

Modified records must satisfy:

- Valid numerical ranges.
- Expected data types.
- Relevant relationships between network features.
- Consistency between derived features and the values from which they are calculated.

Perturbations that produce invalid network records will be excluded.

A perturbed record will also be excluded from the primary stability analysis if its predicted class differs from that of the original record.

Changes in prediction probability will be recorded because an unchanged class does not necessarily imply unchanged model behaviour.

### 8.2 Randomness control

LIME uses randomly generated samples when constructing local explanations.

Differences between repeated explanations could therefore result from random sampling rather than changes to the input record.

The proposed approach is to use reproducible per-record seeds and reset the relevant random state before generating each paired explanation.

Paired repeated-seed measurements may be considered if required.

Pilot tests on unchanged records will assess the effectiveness of the selected randomness control.

### 8.3 Stability measurement

For each eligible record, the original and perturbed top-five feature sets will be compared separately for each explanation method.

$$
S_m(x,x')=J(T_m(x),T_m(x'))
$$

Where:

- m is the explanation method.
- x is the original record.
- x' is the perturbed record.
- T is the top-five feature set.

Higher values indicate greater consistency in the selected features under the specified perturbations.

This measures top-five feature stability rather than complete attribution stability.

### Stability experiment workflow

```mermaid
flowchart TB
    START["Original record"]
    PRED["Original prediction"]
    PERT["Apply numerical perturbation"]
    VALID{"Valid record?"}
    CLASS{"Same predicted class?"}
    ORIGINAL["Original explanations"]
    MODIFIED["Perturbed explanations"]
    SUCCESS{"Both explanations available<br/>for this method?"}
    COMP["Calculate stability<br/>for this method"]
    INV["Exclude: invalid perturbation"]
    CHANGE["Exclude: changed class"]
    FAIL["Exclude: explanation failure"]
    RES["Record results and exclusions"]

    START --> PRED
    PRED --> PERT
    PERT --> VALID
    VALID -- No --> INV
    VALID -- Yes --> CLASS
    CLASS -- No --> CHANGE
    CLASS -- Yes --> ORIGINAL
    CLASS -- Yes --> MODIFIED
    ORIGINAL --> SUCCESS
    MODIFIED --> SUCCESS
    SUCCESS -- No --> FAIL
    SUCCESS -- Yes --> COMP
    INV --> RES
    CHANGE --> RES
    FAIL --> RES
    COMP --> RES

    classDef head fill:#1f2937,stroke:#1f2937,color:#f9fafb
    classDef box fill:#eef2f7,stroke:#475569,color:#1f2937
    classDef excluded fill:#f1e4e4,stroke:#9a6666,color:#422626

    class START,COMP,RES head
    class PRED,PERT,VALID,CLASS,ORIGINAL,MODIFIED,SUCCESS box
    class INV,CHANGE,FAIL excluded
```

**Figure 2.** Proposed stability experiment. Explanations are generated under controlled random conditions. Invalid perturbations, changed predictions and explanation failures are recorded separately.

### 8.4 Exclusion handling

The experiment will report:

- Number of sampled records.
- Number of invalid perturbations.
- Number of changed predictions.
- Number of explanation failures for each method.
- Number of retained records for each method.

Direct comparisons between SHAP and LIME stability will use records for which both methods produced valid stability measurements.

Exclusion rates will also be considered when interpreting the results, as retained records may not fully represent the original sample.

This experiment addresses ER-06–08.

## 9. Experiment 3: Explanation generation time

This experiment measures the time required to generate individual explanations.

Both methods will be evaluated using:

- The same trained Random Forest.
- The same input records.
- The same target class.
- The same hardware and software environment.
- Fixed, documented method-specific settings.
- Consistent timing boundaries.

Measurements will use a suitable high-resolution monotonic timer, such as Python's `time.perf_counter()`.

The proposed primary measurement covers the generation of one explanation in the selected feature representation, including any preprocessing or prediction calls required by the explanation method.

One-off explainer initialisation will be measured separately where relevant.

Dashboard rendering, traffic replay delays, file writing and unrelated metric calculations will not be included.

Caching will be disabled during the timing experiments. Warm-up procedures, thread settings and execution order will be documented.

Repeated measurements will be taken to account for runtime variability. The number of repeats and final timing boundaries will be established through pilot testing.

Results will include mean, median and variability for both methods.

The conclusions will apply to the selected SHAP and LIME configurations rather than every possible implementation of either method.

This experiment addresses ER-09.

## 10. Statistical analysis

The explanation experiments use a paired design because both methods explain the same sampled records.

Results will be analysed at record level and summarised across the sample.

| Experiment | Main results | Proposed presentation |
|---|---|---|
| Classification | F1, precision, recall | Comparison table and confusion matrices |
| Feature agreement | Jaccard, Spearman, Kendall | Summary statistics and distributions |
| Stability | Before/after Jaccard | Paired comparison and distributions |
| Generation time | Time per explanation | Summary statistics and runtime distributions |

Where appropriate, summaries will include:

- Mean and median.
- Standard deviation.
- Interquartile range.
- Number of valid measurements.
- Number of failed or excluded records.

Stability and generation-time comparisons will retain the pairing between methods. Differences between paired observations may also be reported.

Confidence intervals or statistical significance tests will be considered where justified by the research design, observed distributions and dependence between network records.

No statistical test will be selected solely because it produces a significant result.

The analysis will consider whether the observed differences are meaningful, rather than relying only on statistical significance.

## 11. Reproducibility

All experiments will run independently of the Streamlit dashboard.

Each experimental run will retain:

- Dataset and partition information.
- Model and preprocessing configurations.
- Sample identifiers.
- Random seeds.
- Explainer settings.
- Perturbation settings.
- Library versions.
- Hardware information.
- Per-record results.
- Summary statistics and exclusions.

Results will be saved in separate run folders within `results/`.

Numerical reproducibility will be assessed using documented tolerances. Timing measurements and run-specific metadata will not be expected to reproduce exactly.

The final dissertation results must be traceable to the configurations and outputs used to produce them.

This addresses NFR-02 and ER-10.

## 12. Software testing

The software will be tested separately from the research experiments.

Unit tests will cover data validation, preprocessing, feature mapping, feature ranking, perturbation validation and evaluation metrics.

Integration tests will assess saved model loading, replay functionality, alert generation and explanation generation.

The dashboard will be evaluated through developer-led functional walkthroughs against the acceptance criteria in `docs/requirements.md`.

Synthetic data will be used for tests where possible.

No human participants will be involved.

## 13. Threats to validity

| Threat | Implication | Proposed mitigation |
|---|---|---|
| Dataset limitations | Results may not generalise to modern networks. | Restrict conclusions to the selected dataset. |
| Single explanation model | Results may differ for other classifiers. | Keep the Random Forest fixed and document its configuration. |
| Feature dependencies | Perturbations may create unrealistic records. | Apply documented validity checks. |
| Explainer randomness | LIME sampling may affect stability. | Control and record random states. |
| Feature representation | Encoding and aggregation may affect rankings. | Use a consistent feature mapping. |
| Sampling bias | Selected records may not represent the full test set. | Use reproducible sampling and report class distributions. |
| Exclusion bias | Retained stability records may differ from excluded records. | Report exclusion reasons and effective sample sizes. |
| Timing variability | Hardware and background processes may affect measurements. | Use repeated measurements under equivalent conditions. |

Agreement and stability are not direct measurements of explanation faithfulness or practical usefulness to security analysts.

The absence of human evaluation also prevents conclusions about whether the console improves analyst decision-making.

These limitations will be considered when interpreting the experimental results.

## 14. Ethics

The project uses publicly available secondary data. No live traffic will be captured and no human participants or personal data will be collected.

The university ethics form has been submitted. Supervisor confirmation remains pending.

Dataset-dependent implementation and experimentation will begin only after the necessary confirmation has been received.

The dataset will not be redistributed through the public repository. Private correspondence and ethics documentation will also remain outside the repository.

AI assistance will be documented in `AI_USAGE.md` in accordance with the university's requirements.

## 15. Outstanding methodological decisions

| Decision | Current position |
|---|---|
| Dataset distribution | Official UNSW-NB15 partitions proposed |
| Preprocessing | To be established after dataset inspection |
| Model hyperparameters | To be selected using training data |
| F1 averaging | Malicious-class binary F1 proposed |
| Sample size | 1,000–2,000 proposed |
| Sampling strategy | Reproducible stratified sampling proposed |
| Explanation target | Predicted-class probability proposed |
| SHAP configuration | TreeExplainer; background and output settings TBD |
| LIME configuration | LimeTabularExplainer; sampling settings TBD |
| Feature mapping | Common original feature representation proposed |
| Ranking convention | Absolute attribution magnitude proposed |
| Perturbation rules | To be established from feature definitions |
| Randomness control | Paired per-record seeds proposed |
| Timing boundaries | Individual explanation generation proposed |
| Measurement repeats | To be established through pilot testing |
| Statistical inference | To be justified before final evaluation |

These decisions will be refined through further research, pilot experiments and supervisor review before final evaluation.

## 16. Supporting literature

The academic basis for the selected methodology is discussed in `docs/literature-review.md`.

Relevant technical documentation:

- [scikit-learn: Common pitfalls and recommended practices](https://scikit-learn.org/stable/common_pitfalls.html)
- [SHAP: TreeExplainer](https://shap.readthedocs.io/en/stable/generated/shap.TreeExplainer.html)
- [LIME documentation](https://lime-ml.readthedocs.io/en/latest/lime.html)
- [SciPy: Spearman's rank correlation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.spearmanr.html)
- [SciPy: Kendall's tau](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.kendalltau.html)

This methodology remains a proposed experimental plan rather than a record of completed research.
