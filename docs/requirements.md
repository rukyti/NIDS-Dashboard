# Requirements Specification

**Draft v0.1**, December 2026

These are proposed requirements. None of the functionality described here has been implemented yet.

## 1. Purpose and scope

The system supports my final-year project, *Design and Evaluation of an Explainable Machine Learning-Based Network Intrusion Detection Console*, and its research question:

> How do SHAP and LIME compare in feature agreement, explanation stability and generation time when explaining machine-learning-based network intrusion predictions?

It has two parts. They share the same data preparation, saved artefacts and explanation component, but run separately.

The intrusion detection console replays recorded UNSW-NB15 records, classifies each one with a Random Forest and raises an alert for each record predicted as malicious. In a Streamlit dashboard, the user can select an alert and compare its SHAP and LIME explanations side by side. The console supports demonstration and alert inspection only.

The experimental framework is a set of scripts that run without the dashboard. They compare the two classifiers and evaluate SHAP and LIME on the same held-out records, then save the results to file. The research findings come from this framework, not from the console.

The project is limited to recorded UNSW-NB15 data, binary classification (benign or malicious), a Logistic Regression baseline and a Random Forest primary model. SHAP and LIME are applied to the Random Forest only. Everything runs locally on a single machine. Section 6 lists what is excluded.

Each requirement has an ID, a priority and an acceptance criterion. Priorities use MoSCoW (Must, Should, Could) and are proposals for supervisor review. Items marked TBD depend on the open methodological decisions listed in the README.

## 2. Functional requirements

| ID | Requirement | Priority | Acceptance criterion |
|---|---|---|---|
| FR-01 | The system loads the selected UNSW-NB15 files from a local folder set in configuration. The exact distribution and partitions are TBD. | Must | With the files in `data/`, the records load with their original columns. If a file is missing, loading stops with a message naming it. |
| FR-02 | Loaded data is checked for expected columns, data types and binary label values. A summary of row counts, class counts, missing values and duplicate records is produced. | Must | A summary is saved for each partition. A test file with a missing or wrongly typed column fails with a message naming the column. |
| FR-03 | The data is split into training data and a held-out test set before any preprocessing is fitted. Tuning uses validation data or cross-validation within the training data, with preprocessing fitted as described in FR-04. Whether the official UNSW-NB15 partitions are kept is TBD. | Must | Split sizes and class counts are recorded, and the same configuration always produces the same split. |
| FR-04 | Preprocessing is fitted only on the data used to train a model. During tuning, it is fitted on the training portion or, with cross-validation, refitted within each training fold and applied to the matching validation fold. The final preprocessing is fitted on the full training data and applied unchanged to all other records, including replayed records. Encoding and scaling methods are TBD. | Must | A unit test confirms that, in each fold, preprocessing is fitted only on that fold's training rows (for example, a category present only in the validation fold is not learned). Replay and explanation use the Random Forest's final fitted preprocessing, which always produces the same feature columns in the same order. |
| FR-05 | A Logistic Regression baseline and a Random Forest primary model are trained to classify records as benign or malicious. Hyperparameter search spaces are TBD. | Must | Both models train from a configuration file and output class probabilities for held-out records. |
| FR-06 | Both classifiers are evaluated on the same held-out test set once model selection is complete (see ER-01). | Must | A metrics file is saved for each model, computed from the same held-out records. |
| FR-07 | Each trained classifier is saved to disk with its fitted preprocessing. The console loads only the Random Forest and its fitted preprocessing, while the experimental framework loads both classifiers with their fitted preprocessing. Neither retrains models. | Must | Reloaded artefacts give identical predictions to the originals on the same records. The console runs without the Logistic Regression artefact present, and neither the console nor the experiments run training code. |
| FR-08 | The replay engine passes recorded records to the classifier one at a time, simulating continuous monitoring, and the user can start and stop replay from the dashboard. Training or validation records are used during development, and held-out records may be replayed for the final demonstration once the model and experimental settings are fixed. No live traffic is captured. | Must | In a test replay, replay starts and stops on request, each record is processed once, in order, and replay ends cleanly when the records run out. |
| FR-09 | The user can pause and resume replay from the dashboard. These controls are useful for demonstration but not essential, as alerts can be inspected while replay continues. | Should | Unit tests confirm both state changes. After a pause, replay resumes from the next unprocessed record, with none skipped or repeated. |
| FR-10 | The user can adjust replay speed while replay is running. The speed range is TBD. | Must | At a higher setting, more records are processed in the same period, as shown by the processed-records counter. |
| FR-11 | Each replayed record is transformed with the fitted preprocessing and classified by the Random Forest as benign or malicious, with its malicious-class probability. | Must | Every processed record has a stored prediction and probability, matching the experimental framework's prediction for the same record. |
| FR-12 | An alert is created and stored automatically for every record predicted as malicious. Alerts are kept for the current session. | Must | In a test replay, the number of stored alerts equals the number of malicious predictions. Alerts continue to be added while another alert is being inspected. |
| FR-13 | The Streamlit dashboard shows the replay controls, a monitoring overview (records processed, benign and malicious counts, alerts) and recent traffic with each record's predicted class and probability. | Must | During a demonstration replay, each element is present and the counts match the replay engine's totals. |
| FR-14 | The user can select an alert from the alert list and view the record's feature values, predicted class and probability, independently of replay. | Must | Selecting any alert shows that record's details, and replay state and stored alerts are unchanged. |
| FR-15 | When an alert is selected, SHAP and LIME explanations are generated for the same prediction, from the same record, fitted preprocessing and Random Forest. | Must | A test confirms that both explainers receive the same record and model and explain the same model output. |
| FR-16 | Both explanations are mapped to a common feature representation, and the five most influential features from each are identified. The mapping of encoded features, the ranking convention and the handling of ties and missing features are TBD. | Must | Both explanations give values for the same set of features. Unit tests with known attribution values return the expected top five. |
| FR-17 | The dashboard shows the SHAP and LIME top-five features side by side for the selected alert, marking features that appear in both. | Must | For any selected alert, both lists appear together, labelled by method, with shared features marked. |
| FR-18 | Experiments run from the command line without the dashboard, using a configuration file for data, models, sample and explainer settings. | Must | Each experiment completes from a single command while the dashboard is not running. |
| FR-19 | Each experiment run writes per-record results and summary statistics as CSV files to its own folder in `results/`. | Must | After a run, its folder contains both files and they load into pandas without errors. |

## 3. Non-functional requirements

| ID | Area | Requirement | Priority | Acceptance criterion |
|---|---|---|---|---|
| NFR-01 | Modularity and maintainability | Code follows the repository structure: preprocessing, models, replay, explainability and dashboard modules in `src/`, with experiments in `experiments/`. The dashboard handles presentation only, and the explanation component is shared by the dashboard and the experiments. | Must | Core modules can be imported and tested without Streamlit. Code review finds no model, explanation or metric logic in the dashboard code and no separate copy of the explanation code in the experiments. |
| NFR-02 | Reproducibility | Numerical results can be reproduced from a saved configuration. Seeds used for splitting, training, sample selection and LIME are recorded with each run, and library versions are pinned in `requirements.txt`. Tolerances for comparing repeated runs are TBD and will be documented, and the control of explainer randomness is provisional (see ER-07). | Must | Re-running the same configuration on the same machine reproduces all numerical results within the documented tolerances. Timing measurements and run-specific metadata, such as run identifiers and timestamps, are excluded from the comparison. |
| NFR-03 | Usability | The dashboard uses clear labels, and an alert can be inspected with both explanations directly from the alert list. | Should | A developer walkthrough checklist confirms this inspection path, and that every table and chart is labelled with its method and with feature names that correspond to UNSW-NB15 features. |
| NFR-04 | Computational efficiency | Explanations are generated only for selected alerts, not for every replayed record, and are reused if the same alert is selected again. Acceptable explanation and run times are TBD once runtimes have been measured. | Should | Selecting the same alert twice does not regenerate its explanations. Each experiment run records its total running time and the hardware used. |
| NFR-05 | Reliability and error handling | Missing files, missing saved artefacts, malformed records and failed explanations produce a clear message rather than a crash. In experiments, a failure on one record is logged and the run continues. | Should | Tests with a missing file, a missing artefact and a malformed record each produce a readable error. Records that fail during an experiment are listed in the run log and counted in the results. |
| NFR-06 | Testability | Validation, preprocessing, feature mapping, ranking, perturbation and metric functions have pytest tests that use small synthetic data. | Must | The test suite passes without the UNSW-NB15 files present. Metric tests include hand-calculated cases with ties, identical sets and disjoint sets. |
| NFR-07 | Data integrity and leakage prevention | No information from the held-out test set is used in preprocessing, training or tuning. Record identifiers and the label columns (binary label and attack category) are excluded from model inputs, and duplicate records across partitions are reported. The final feature list and the handling of duplicates are TBD after dataset inspection. | Must | Unit tests confirm that fitted preprocessing is unchanged when held-out records are altered, for example that a category found only in held-out data is not learned. The saved feature list excludes identifier and label columns. |
| NFR-08 | Ethical and responsible data use | Only the publicly available UNSW-NB15 dataset is used, in line with its terms of use. Dataset-dependent work starts only after supervisor ethics confirmation. No live traffic is captured, no personal data is collected and no human participants are involved. The dataset is cited but not redistributed. As the repository is public, it records only that ethics confirmation was received and when; the confirmation itself, correspondence and personal details are kept privately. | Must | A dated note in `docs/progress-log.md` records ethics confirmation before any dataset-dependent work, with no correspondence, names or other personal details. `git ls-files` lists no dataset files. The dashboard states that traffic is replayed from recorded data. |

## 4. Research and evaluation requirements

| ID | Requirement | Priority | Acceptance criterion |
|---|---|---|---|
| ER-01 | Logistic Regression and Random Forest are compared on the same full held-out test set. F1-score is the primary metric, with supporting metrics such as precision, recall and the confusion matrix. The F1 averaging method is TBD. | Must | Metrics for both models are computed from identical held-out records and saved. The test set is used only after model selection is final. |
| ER-02 | Explanation experiments use one shared sample of held-out records. Following supervisor feedback, the original 100 records are increased to a proposed 1,000–2,000. The final size depends on sampling feasibility, class representation and explanation runtime, subject to supervisor review. The sampling strategy is TBD. | Must | The sampled record list is saved and the same list is used for ER-03 to ER-09. Sample size and sampling strategy are recorded in the configuration. |
| ER-03 | SHAP and LIME explain the same Random Forest predictions for the sampled records, using the same fitted preprocessing, model and target class. The target class is TBD. | Must | Each result row links the SHAP and LIME explanations to the same record, prediction and saved model. |
| ER-04 | Feature agreement is measured for each record as the Jaccard similarity between the SHAP and LIME top-five feature sets, and summarised across the sample (mean, median and distribution). If either explanation fails for a record, that record is excluded from the agreement results and the failure is recorded with the method and reason; no value is substituted. | Must | Every sampled record has either a Jaccard value or a recorded exclusion, and summary statistics state how many records they include. The metric function passes hand-calculated tests. |
| ER-05 | Following supervisor feedback, Spearman's rank correlation and Kendall's tau are calculated for each record between the SHAP and LIME feature rankings, and summarised across the sample. A coefficient that is undefined, for example because one ranking has no variation, is recorded as undefined and left out of the summaries rather than replaced with a default value. Failed explanations are handled as in ER-04. The features included in the rankings and the treatment of ties are TBD. | Must | Every sampled record has either both coefficients or a recorded reason for each missing value, and summary statistics state how many records they include. Calculations match hand-calculated examples, including tied ranks and a ranking with no variation. |
| ER-06 | Stability is tested by making small, plausible changes to selected numerical features of each sampled record. A perturbed record is kept only if it passes validity checks and its predicted class is unchanged. The checks cover value ranges, data types and logical relationships between features, for example derived features staying consistent with the features they are calculated from. The perturbation size and type and the relationship rules are TBD after dataset inspection. | Must | Every retained perturbed record passes all validity checks, including the documented relationship rules, and has the same predicted class as its original. |
| ER-07 | For each retained record, the top-five features of the original and perturbed explanations are compared using Jaccard similarity, separately for SHAP and LIME. Explainer randomness, mainly from LIME's sampling, is controlled in the same way for both explanations, so that differences reflect the perturbation rather than random variation. The control method, such as a fixed seed or repeated explanations, is provisional. | Must | Before/after Jaccard values are saved per record and per method, with summary statistics. The randomness control and seeds are recorded, and repeating an explanation under the recorded control reproduces the same top-five features. |
| ER-08 | Records excluded from the stability analysis are counted and reported under three separate reasons: invalid perturbation, changed predicted class and explanation failure. Explanation failures are recorded per method. | Must | For each method, retained and excluded records add up to the sample size. Checks run in a fixed order (validity, prediction, explanation), so each exclusion has a single recorded reason. |
| ER-09 | Explanation generation time is measured for SHAP and LIME under equivalent conditions: the same records, model, hardware and timing boundaries. Each method uses its own documented settings (for example, the SHAP explainer type and the LIME sample count), fixed for the whole run. Repeated measurements are summarised by mean, median and variability. Where the timing boundaries are drawn, the method settings and the number of repeats are TBD. | Must | Per-record times are saved for each method, and the method settings, timing boundaries and hardware are documented with the results. |
| ER-10 | Each experiment run is defined by a saved configuration (seeds, sample, explainer and perturbation settings), and its results are stored with that configuration and the library versions used. | Must | Each results folder contains the configuration, the sampled record list and the library versions. Every result reported in the dissertation can be traced to a results folder. |

SHAP and LIME attribution values have different meanings, so comparisons use feature rankings and sets rather than raw values. Agreement between the two methods will not be treated as evidence that either explanation is faithful to the model.

## 5. Optional requirements

| ID | Requirement | Priority | Acceptance criterion |
|---|---|---|---|
| OPT-01 | What-if analysis: the user edits feature values of a selected alert and sees the updated Random Forest prediction and explanations. This is an optional extension, attempted only if time and feasibility allow, and is not part of the experimental evaluation. | Could | If implemented, editing a feature value updates the prediction and both explanations for the edited copy, without changing the stored alert or the replay. |

## 6. Out of scope

- Live network traffic capture or packet inspection. All traffic is replayed from recorded data.
- Intrusion prevention, automated responses and production use.
- Enterprise deployment, such as multi-user access, authentication, databases, cloud hosting or integration with other security tools.
- Testing with human participants, including usability studies.
- Multi-class classification of attack categories.
- Datasets other than UNSW-NB15, classifiers other than Logistic Regression and Random Forest, and explanation methods other than SHAP and LIME, unless later justified and agreed with my supervisor.

## 7. Requirements traceability

Objective numbers follow the README. Objective 1 (literature review) has no system requirements. Acceptance criteria will be checked during functional testing of the completed system (Objective 8).

| Requirements | Objectives | Components | Verification |
|---|---|---|---|
| FR-01 to FR-04 | O2 | Data partition and preprocessing (`src/preprocessing/`) | Unit tests on synthetic data; validation summary |
| FR-05 to FR-07 | O3 | Model training and saved artefacts (`src/models/`) | Training run on synthetic data; reload test; metrics files |
| FR-08 to FR-12 | O5 | Replay engine (`src/replay/`) | Unit tests of replay states and alert counts; test replay |
| FR-13 to FR-17 | O6 | Streamlit dashboard (`src/dashboard/`), explanation component (`src/explainability/`) | Unit tests for mapping and top-five selection; dashboard walkthrough |
| FR-18, FR-19 | O7 | Experimental framework (`experiments/`), results (`results/`) | End-to-end run on a small sample; output file checks |
| NFR-01 | O4 | All components | Code review; core modules tested without Streamlit |
| NFR-02 | O3, O7 | Model training, experimental framework | Repeat-run comparison of results files |
| NFR-03, NFR-04 | O6, O7 | Dashboard, explanation component, experimental framework | Walkthrough checklist; recorded run times |
| NFR-05, NFR-06 | O8 | All components | Fault tests; test suite run without the dataset |
| NFR-07 | O2, O3 | Data partition and preprocessing, model training | Unit tests; review of the saved feature list and duplicate report |
| NFR-08 | O8 | Whole project | Ethics record in progress log; `git ls-files` check; dashboard wording |
| ER-01 | O3 | Experimental framework | Inspection of saved metrics |
| ER-02 to ER-10 | O7 | Experimental framework, explanation component, results | Hand-calculated metric tests; checks on results folders and run records |
| OPT-01 | O6 | Dashboard, explanation component | Demonstration, if implemented |
