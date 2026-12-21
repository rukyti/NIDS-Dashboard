
# Background research

**Draft v0.1**, December 2026

These are working research notes for the project, not the final dissertation literature review. They explain the basis for the current requirements and identify decisions that still need investigation. The system has not been implemented and no experiments have been run.

## 1. Research question

> How do SHAP and LIME compare in feature agreement, explanation stability and generation time when explaining machine-learning-based network intrusion predictions?

The project focuses on local explanations of individual predictions made by a Random Forest trained on UNSW-NB15. Logistic Regression is used as a classification baseline. The console demonstrates the predictions and explanations during recorded traffic replay; the comparative results will come from separate experiments.

## 2. Intrusion detection and machine learning

A network intrusion detection system identifies network activity that may indicate an attack. Signature-based systems look for known patterns, whereas anomaly-based systems look for deviations from expected behaviour. Supervised machine learning provides another way to classify traffic using labelled examples. These approaches are not mutually exclusive.

Sommer and Paxson (2010) discuss the difficulties of applying machine learning to operational intrusion detection. Network behaviour changes, false alarms have a cost, and experimental results do not necessarily carry over to an operational network. Arp et al. (2022) examine methodological problems in security-related machine learning, including data leakage and unrealistic evaluation conditions.

These issues are relevant even when the purpose is to evaluate explanations rather than develop a new classifier. A high F1-score does not establish that the model uses meaningful features or that its explanations are reliable.

For this project, recorded traffic is sufficient to demonstrate the console and run controlled experiments. Live traffic capture, attack prevention and production deployment are outside the scope.

## 3. Dataset and classifiers

### UNSW-NB15

UNSW-NB15 was developed by Moustafa and Slay (2015) using normal and generated attack traffic. It contains labelled network records with features describing connections, packet counts, byte counts, protocols and other traffic statistics. The official dataset page describes a training partition of 175,341 records and a test partition of 82,332 records, separate from the full dataset.

The data is suitable for binary classification and local feature explanations. Its use in other intrusion detection studies also provides a basis for comparing experimental approaches. However, it was created in a controlled environment in 2015 and is not representative of every modern network. Binary classification also hides differences between attack categories.

The official partitions are the current candidate, not a final decision. After ethics confirmation, the files, labels, feature definitions, class distributions and duplicate records will be checked. The attack category and record identifiers will be excluded from the model inputs. Preprocessing will be fitted on training data only, including within each training fold during cross-validation. The held-out test set will not be used to select models or experimental settings (Arp et al., 2022; scikit-learn documentation).

### Logistic Regression and Random Forest

Logistic Regression provides a relatively simple baseline. It models the log-odds of a class using a linear combination of the input features. Random Forest combines decision trees and can capture nonlinear relationships and interactions between features (Breiman, 2001).

Random Forest is the primary classifier because it is suitable for tabular data and can be explained using TreeSHAP. Its performance relative to Logistic Regression will be measured rather than assumed.

Both classifiers will be evaluated on the same held-out records, using F1-score as the primary metric alongside precision, recall and a confusion matrix. The averaging convention and classification threshold will be documented. SHAP and LIME will only be applied to the Random Forest, so differences between classifiers do not become part of the explanation comparison.

## 4. SHAP and LIME

Both methods explain an existing model rather than change how it is trained. They produce feature-based explanations, but the values they assign to features have different meanings.

SHAP (Lundberg and Lee, 2017) attributes the difference between a reference output and a prediction to individual features. TreeSHAP provides an efficient way of calculating these contributions for tree-based models (Lundberg et al., 2020). The contributions depend on the model output being explained and assumptions about feature dependence and reference data.

LIME (Ribeiro et al., 2016) samples around an input record, queries the classifier and fits a simpler local model. Its weights describe this local approximation. They depend on the sampled neighbourhood, weighting, feature selection and random seed. The sampled records may not always represent plausible network traffic.

The proposed implementations are TreeExplainer and LimeTabularExplainer. Their configurations remain subject to investigation. Both need to explain the same class and model output for the same record. The SHAP output settings will be checked against the Random Forest probability function used by LIME.

Feature encoding also needs attention. For example, one categorical network feature may become several model input columns after encoding, while a LIME explanation may describe a feature using a value range. A documented mapping back to common feature names is needed before comparing rankings. Raw SHAP and LIME values will not be compared directly.

## 5. Related work

| Study | Findings relevant to the project | Limitations and implications |
|---|---|---|
| Krishna et al. (2024) | Examine disagreement between explanation methods and propose several ways to measure it, including feature and rank agreement. | The problem is not specific to intrusion detection. Agreement needs to be measured in the selected network setting rather than assumed. |
| Arreche et al. (2024) | Evaluate SHAP and LIME using six criteria, including efficiency and stability, across seven classifiers and three intrusion detection datasets. | Their broader evaluation is not the same as a local, paired comparison on one fixed Random Forest. Results from other models and datasets cannot be assumed to apply here. |
| Hermosilla et al. (2025) | Compare top-five feature sets using Jaccard similarity on ten selected UNSW-NB15 records. Four of the ten have identical top-five sets. | Ten selected records provide limited evidence about the wider population. A larger, reproducible sample and rank correlations would provide a more detailed comparison. |
| Ağgül (2026) | Reports mean top-five Jaccard scores between 0.15 and 0.40 across the studied settings. Some overlap also occurs between different records with the same predicted class. | The local analysis uses fitted Transformer models rather than the proposed Random Forest. Agreement may reflect class-wide patterns and is not evidence of faithfulness on its own. |
| Fataki and Motumbe (2026, preprint) | Investigate explanation reliability, including input perturbations and random-seed variation, across several datasets and classifiers, including UNSW-NB15 and Random Forest. | This overlaps directly with the proposed experiments. It is not peer reviewed and its results need further scrutiny. The project cannot claim to be the first comparison of this kind. |

These studies establish a basis for comparing the methods, but use different models, samples and evaluation settings. Their results should not be pooled into a single claim about which explainer is better.

## 6. Evaluation approach

### Feature agreement

The proposed comparison uses three measures on explanations of the same prediction:

- Jaccard similarity: the number of shared top-five features divided by the number of distinct features across the two sets.
- Spearman's rank correlation: agreement in the ordering of feature importance.
- Kendall's tau: agreement between pairs of ranked features. Tau-b is a candidate because it accounts for tied ranks.

Jaccard measures feature overlap but ignores order. Rank correlation addresses a different part of the disagreement problem (Krishna et al., 2024). A common feature space, ranking convention and treatment of missing features and ties must be defined before these metrics are used. Ranking by absolute attribution magnitude is a candidate, with signs retained separately. Undefined coefficients and failed explanations will be recorded rather than replaced with arbitrary values.

### Explanation stability

Alvarez-Melis and Jaakkola (2018) motivate the study of whether explanations remain similar for nearby inputs. For network records, changing a feature independently may create a record that could not occur in practice.

The experiment will compare each method's original and perturbed top-five feature sets using Jaccard similarity. Perturbations must respect feature types, value ranges and logical relationships between network measurements. Only valid records whose predicted class remains unchanged will be retained. Changes in predicted probability are also worth recording, as an unchanged class does not mean the underlying prediction is unchanged.

LIME's sampling variability needs to be controlled separately from input changes. Fixed per-record seeds or paired repeated-seed measurements are candidates. The final approach and acceptance criteria will be settled in the methodology. Exclusions will distinguish invalid perturbations, changed predictions and explanation failures.

### Generation time

Arreche et al. (2024) include computational efficiency in their explanation evaluation. TreeSHAP and LIME have different computational requirements, so their generation times will be measured using documented method-specific settings rather than assuming that one is faster.

The measurements will use the same records, fitted model and hardware. Explainer initialisation, warm-up, preprocessing, feature mapping and caching need explicit timing boundaries. Dashboard rendering and replay delays will be excluded. Repeated measurements will be summarised using mean, median and variability.

### Sampling

Following supervisor feedback, the original sample of 100 records is increased to a proposed 1,000–2,000 held-out records. The final size and sampling strategy depend on class representation and runtime. Any pilot work to establish feasibility or select settings will use training or validation data, not the final test sample.

The same sample will be used by both methods. Results will retain record identifiers and exclusion counts so that comparisons can be made on a common set of successful explanations. The proposed sample size is a practical target, not a statistically established minimum.

## 7. Research focus and contribution

SHAP and LIME have already been compared in intrusion detection, including on UNSW-NB15. The project will build on this work through a focused comparison of feature agreement, input-perturbation stability and generation time for one fitted Random Forest. The replay console will provide a way to inspect individual explanations, separate from the experiments used to answer the research question.

The aim is not to develop a new explanation method or establish which method is universally better. The conclusions will apply to the selected model, dataset and explainer configurations. Agreement and stability alone cannot establish faithfulness, causal relevance or usefulness to security analysts. No human evaluation is planned.

## 8. Links to requirements

| Requirements | Research basis or design rationale |
|---|---|
| FR-01–06, NFR-07, ER-01 | UNSW-NB15 documentation; Arp et al. (2022); Breiman (2001). Data preparation, classifier selection and fair evaluation. |
| FR-07–14 | Project-specific design choices for a recorded-traffic demonstration, with operational claims limited in line with Sommer and Paxson (2010). |
| FR-15–17, ER-03 | Ribeiro et al. (2016); Lundberg and Lee (2017); Lundberg et al. (2020); Krishna et al. (2024). Common prediction and comparable feature representation. |
| ER-02, ER-04–05 | Hermosilla et al. (2025); Krishna et al. (2024); supervisor feedback. The sample target and additional correlation measures are project decisions. |
| ER-06–08 | Alvarez-Melis and Jaakkola (2018); Ağgül (2026); Fataki and Motumbe (2026, preprint). Perturbation validity, repeatability and exclusion handling. |
| NFR-04, ER-09 | Arreche et al. (2024); generation time and on-demand explanation design. |
| FR-18–19, NFR-01–03, NFR-05–06, ER-10 | General software engineering, verification and reproducibility practices. Separate experiments from the interface and retain configurations and results. |
| NFR-08 | University ethics process and dataset terms. Supervisor confirmation is pending. |
| OPT-01 | Optional demonstration feature, not needed to answer the research question. |

The requirements are still a draft. The sources inform the decisions but do not prescribe the exact dashboard design, sample size or software architecture.

## 9. References

- Alvarez-Melis, D. and Jaakkola, T.S. (2018). [On the Robustness of Interpretability Methods](https://arxiv.org/abs/1806.08049). Workshop paper.
- Arp, D. et al. (2022). [Dos and Don'ts of Machine Learning in Computer Security](https://www.usenix.org/conference/usenixsecurity22/presentation/arp). USENIX Security Symposium.
- Arreche, O. et al. (2024). [E-XAI: Evaluating Black-Box Explainable AI Frameworks for Network Intrusion Detection](https://doi.org/10.1109/ACCESS.2024.3365140). IEEE Access.
- Ağgül, B. (2026). [Reliability diagnostics for post-hoc explanations in network intrusion detection: a SHAP–LIME agreement study](https://doi.org/10.3389/fdata.2026.1934235). Frontiers in Big Data.
- Breiman, L. (2001). [Random Forests](https://doi.org/10.1023/A:1010933404324). Machine Learning, 45, 5–32.
- Fataki, C.A. and Motumbe, P.K. (2026). [How Reliable Are SHAP and LIME Explanations for Network Intrusion Detection? Stability, Faithfulness and Manipulability](https://arxiv.org/abs/2612.24426). Preprint, not peer reviewed.
- Hermosilla, P. et al. (2025). [Use of Explainable Artificial Intelligence for Analyzing and Explaining Intrusion Detection Systems](https://doi.org/10.3390/computers14050160). Computers, 14(5), 160.
- Krishna, S. et al. (2024). [The Disagreement Problem in Explainable Machine Learning: A Practitioner's Perspective](https://openreview.net/forum?id=jESY2WTZCe). Transactions on Machine Learning Research.
- Lundberg, S.M. and Lee, S.I. (2017). [A Unified Approach to Interpreting Model Predictions](https://papers.nips.cc/paper_files/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html). Advances in Neural Information Processing Systems, 30.
- Lundberg, S.M. et al. (2020). [From local explanations to global understanding with explainable AI for trees](https://doi.org/10.1038/s42256-019-0138-9). Nature Machine Intelligence, 2, 56–67.
- Moustafa, N. and Slay, J. (2015). [UNSW-NB15: a comprehensive data set for network intrusion detection systems](https://doi.org/10.1109/MilCIS.2015.7348942). MilCIS.
- Ribeiro, M.T., Singh, S. and Guestrin, C. (2016). [Why Should I Trust You? Explaining the Predictions of Any Classifier](https://arxiv.org/abs/1602.04938). ACM SIGKDD.
- Sommer, R. and Paxson, V. (2010). [Outside the Closed World: On Using Machine Learning for Network Intrusion Detection](https://doi.org/10.1109/SP.2010.25). IEEE Symposium on Security and Privacy.

Technical documentation:

- [UNSW-NB15 official dataset page](https://research.unsw.edu.au/projects/unsw-nb15-dataset).
- [scikit-learn: Common pitfalls and recommended practices](https://scikit-learn.org/stable/common_pitfalls.html).
- [SHAP: TreeExplainer](https://shap.readthedocs.io/en/stable/generated/shap.TreeExplainer.html).

## 10. Remaining research

The initial search used publisher pages, scholarly indexes and preprint records, with searches focused on SHAP–LIME comparisons in NIDS, UNSW-NB15, explanation disagreement, stability and data leakage. It was not a systematic review. Some sources were checked through abstracts or indexed excerpts rather than a full reading. Full-text reading, additional database searches and critical notes are still required for the dissertation.

Before fixing the methodology, the remaining priorities are feature mapping and output alignment, valid perturbation rules, randomness control, sample selection and timing boundaries. The literature and any subsequent pilot results will inform these decisions.

This draft was prepared with AI assistance and requires personal review of the papers, particularly their methods and findings, before use in the assessed report. AI assistance should be recorded in `AI_USAGE.md`.
