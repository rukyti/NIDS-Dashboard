# NIDS-Dashboard

An explainable machine learning-based network intrusion detection console, developed for my BSc Computer Science final-year project at Brunel University London (CS3610).

**Project title:** Design and Evaluation of an Explainable Machine Learning-Based Network Intrusion Detection Console

## Overview

Machine learning classifiers can detect potentially malicious network traffic, but they often give an analyst little indication of why a particular flow was flagged. Post-hoc explanation methods such as SHAP and LIME aim to address this. However, they do not always agree with each other, they may change when the input changes slightly, and they can differ in computational cost.

This project aims to build an intrusion detection console that replays recorded network traffic, classifies each record and explains alerts using both SHAP and LIME. Alongside the console, a separate experimental framework compares the two explanation methods under controlled conditions.

The project combines software development with quantitative experimental research. The console will support demonstration and alert inspection. The research findings will come from controlled experiments rather than the dashboard.

## Research question

How do SHAP and LIME compare in feature agreement, explanation stability and generation time when explaining machine-learning-based network intrusion predictions?

## Aim and objectives

**Aim:** to develop and evaluate an interactive machine learning-based network intrusion detection console using SHAP and LIME, focusing on feature agreement, explanation stability and computational efficiency.

**Objectives:**

1. Review existing research on machine learning for intrusion detection, SHAP, LIME and explanation evaluation.
2. Prepare the UNSW-NB15 dataset for supervised binary classification.
3. Train Logistic Regression and Random Forest classifiers and compare their F1-scores on held-out data.
4. Design the system architecture, covering preprocessing, inference, traffic replay, explanations and the interface.
5. Develop a Python replay engine to simulate continuous network monitoring at adjustable speeds.
6. Integrate SHAP and LIME into a Streamlit dashboard displaying predictions, alerts and explanations.
7. Conduct controlled experiments on feature agreement, explanation stability and generation time.
8. Test the completed system, evaluate its limitations and meet the university's ethics requirements.

## Core functionality

- Replay of recorded UNSW-NB15 traffic records at adjustable speeds. This is simulated monitoring; no live packets are captured.
- Binary classification of each record as benign or malicious.
- An alert list for records predicted as malicious.
- SHAP and LIME explanations for a selected alert, showing the most influential features from each method side by side.
- Scripts that run the evaluation experiments independently of the dashboard and save the results to file.

Interactive what-if analysis is an optional extension, not part of the core implementation.

## Proposed technology stack

- Python
- pandas and NumPy for data handling
- scikit-learn for preprocessing, Logistic Regression and Random Forest
- SHAP and LIME for explanations
- SciPy for rank correlation statistics
- Streamlit for the dashboard
- pytest for testing

Library versions will be pinned in `requirements.txt` once development starts.

## Proposed system architecture

The system has three parts that share saved artefacts but run separately: offline model training, the replay console, and the experimental evaluation.

```mermaid
%%{init: {"theme": "default", "flowchart": {"curve": "step", "nodeSpacing": 40, "rankSpacing": 45, "wrappingWidth": 320}, "themeVariables": {"edgeLabelBackground": "#f8fafc", "lineColor": "#475569"}}}%%
flowchart TB
    subgraph ARCH["System architecture"]
        direction TB
        DATA["<b>UNSW-NB15 dataset</b><br/><span style='font-size:13px'>recorded traffic, held locally</span>"]
        SPLIT["<b>Data partition</b><br/><span style='font-size:13px'>training | held-out test</span>"]

        subgraph OFF["Offline training"]
            direction TB
            TRAIN["<b>Model training</b><br/><span style='font-size:13px'>preprocessing fitted on<br/>training data only</span>"]
            subgraph ART["Saved artefacts"]
                direction TB
                PIPE["<b>Fitted preprocessing</b>"]
                RF["<b>Random Forest</b><br/><span style='font-size:13px'>primary classifier</span>"]
                LR["<b>Logistic Regression</b><br/><span style='font-size:13px'>baseline</span>"]
                %% Invisible links (~~~) only steer the layout
                PIPE ~~~ RF ~~~ LR
            end
            TRAIN --> ART
        end

        subgraph MON["Simulated monitoring"]
            direction TB
            REPLAY["<b>Replay engine</b><br/><span style='font-size:13px'>fitted preprocessing<br/>+ Random Forest<br/>detection · alerts</span>"]
            DASH["<b>Streamlit dashboard</b><br/><span style='font-size:13px'>traffic · alerts · explanations</span>"]
            REPLAY -- "PREDICTIONS, ALERTS" --> DASH
        end

        subgraph EXP["Independent experiments"]
            direction TB
            EVAL["<b>Experimental framework</b><br/><span style='font-size:13px'>both classifiers +<br/>fitted preprocessing</span>"]
            RES["<b>Results</b><br/><span style='font-size:13px'>for statistical analysis</span>"]
            EVAL -- WRITE --> RES
        end

        XAI["<b>Explanation component</b><br/><span style='font-size:13px'>SHAP · LIME, shared<br/>fitted preprocessing<br/>+ Random Forest</span>"]

        DATA --> SPLIT
        SPLIT -- TRAINING DATA --> OFF
        SPLIT -- "HELD-OUT<br/>RECORDS" --> MON
        SPLIT -- "HELD-OUT<br/>RECORDS" --> EXP
        ART -- LOAD --> MON
        ART -- LOAD --> EXP
        ART ~~~ XAI
        DASH <-- "SELECTED RECORD /<br/>EXPLANATIONS" --> XAI
        EVAL <-- "SAMPLE RECORDS /<br/>EXPLANATIONS" --> XAI
    end

    classDef head fill:#1f2937,stroke:#1f2937,color:#f9fafb
    classDef box fill:#eef2f7,stroke:#475569,color:#1f2937
    class SPLIT,RF head
    class DATA,TRAIN,PIPE,LR,REPLAY,DASH,XAI,EVAL,RES box
    style ARCH fill:#f8fafc,stroke:#475569,color:#1f2937
    style OFF fill:#f8fafc,stroke:#94a3b8,color:#1f2937
    style ART fill:#f8fafc,stroke:#94a3b8,color:#1f2937
    style MON fill:#f8fafc,stroke:#94a3b8,color:#1f2937
    style EXP fill:#f8fafc,stroke:#94a3b8,color:#1f2937
```

**Figure 1.** Proposed architecture (v0.1) showing the separate training, replay and experimental components and their inputs.

## System workflow

```mermaid
%%{init: {"flowchart": {"curve": "step", "nodeSpacing": 40, "rankSpacing": 45, "wrappingWidth": 320}, "themeVariables": {"edgeLabelBackground": "#f8fafc", "lineColor": "#475569"}}}%%
flowchart TB
    subgraph FLOW["System workflow"]
        direction TB
        subgraph OFF["Offline"]
            direction LR
            LOAD["<b>Prepare data</b><br/><small>load · validate · split</small>"]
            PRE["<b>Fit preprocessing</b><br/><small>training data only</small>"]
            FIT["<b>Train models</b><br/><small>Logistic Regression baseline · Random Forest</small>"]
            LOAD --> PRE --> FIT
        end
        subgraph RUN["Simulated monitoring"]
            direction LR
            REP["<b>Replay traffic</b><br/><small>continuous · adjustable speed</small>"]
            TRF["<b>Transform record</b><br/><small>reused fitted preprocessing</small>"]
            DET["<b>Random Forest</b><br/><small>predicts class</small>"]
            DEC{"Malicious?"}
            ALERT["<b>Create and store alert</b>"]
            REP --> TRF --> DET --> DEC
            DEC -- YES --> ALERT
            ALERT -- NEXT RECORD --> REP
            DEC -- "NO · NEXT RECORD" --> REP
        end
        subgraph INS["Alert inspection, independent of replay"]
            direction LR
            SEL["<b>Analyst selects alert</b><br/><small>from dashboard alert list</small>"]
            EXP["<b>Generate explanations</b><br/><small>SHAP · LIME</small>"]
            SHOW["<b>Display in dashboard</b><br/><small>side by side</small>"]
            SEL --> EXP --> SHOW
        end
        OFF -- "FITTED PREPROCESSING + RANDOM FOREST" --> RUN
        RUN -. STORED ALERTS .-> INS
    end

    classDef head fill:#1f2937,stroke:#1f2937,color:#f9fafb
    classDef box fill:#eef2f7,stroke:#475569,color:#1f2937
    class FIT,DET head
    class LOAD,PRE,REP,TRF,DEC,ALERT,SEL,EXP,SHOW box
    style FLOW fill:#f8fafc,stroke:#475569,color:#1f2937
    style OFF fill:#f8fafc,stroke:#94a3b8,color:#1f2937
    style RUN fill:#f8fafc,stroke:#94a3b8,color:#1f2937
    style INS fill:#f8fafc,stroke:#94a3b8,color:#1f2937
```

**Figure 2.** Proposed replay workflow (v0.1). Benign predictions do not raise alerts; explanations are generated for selected alerts.

Preprocessing and tuning will use training data (and validation data where appropriate), not the held-out test set. The fitted Random Forest pipeline will be reused for replay and explanation. Development and debugging will use training or validation records. Held-out records may be replayed for the final demonstration once the model and experimental settings are fixed.

## Experimental evaluation

```mermaid
%%{init: {"flowchart": {"curve": "step", "nodeSpacing": 40, "rankSpacing": 45, "wrappingWidth": 320}, "themeVariables": {"edgeLabelBackground": "#f8fafc", "lineColor": "#475569"}}}%%
flowchart TB
    subgraph EVAL["Evaluation framework"]
        direction TB
        TEST["<b>Held-out test data</b><br/><small>never used for training or tuning</small>"]
        A["<b>Classifier performance</b><br/><small>Logistic Regression vs Random Forest<br/>F1-score</small>"]
        S["<b>Shared XAI sample</b><br/><small>1,000–2,000 records (proposed)<br/>SHAP and LIME explain the same Random Forest predictions</small>"]
        B["<b>Feature agreement</b><br/><small>SHAP vs LIME<br/>top-five Jaccard · Spearman · Kendall's tau</small>"]
        C["<b>Explanation stability</b><br/><small>valid perturbations, predicted class unchanged<br/>before/after top-five Jaccard<br/>excluded samples counted</small>"]
        D["<b>Computational efficiency</b><br/><small>generation time<br/>same records, model and hardware</small>"]
        RES["<b>Results</b><br/><small>for statistical analysis</small>"]
        TEST -- FULL TEST SET --> A
        TEST -- SAMPLE --> S
        S --> B
        S --> C
        S --> D
        A --> RES
        B --> RES
        C --> RES
        D --> RES
    end

    classDef head fill:#1f2937,stroke:#1f2937,color:#f9fafb
    classDef box fill:#eef2f7,stroke:#475569,color:#1f2937
    class TEST head
    class A,S,B,C,D,RES box
    style EVAL fill:#f8fafc,stroke:#475569,color:#1f2937
```

**Figure 3.** Proposed evaluation framework (v0.1). The two classifiers use the same held-out test data, while the XAI experiments use a shared sample. Stability is calculated on the eligible perturbed records.

Logistic Regression and Random Forest are compared on the same held-out data, with F1-score as the main metric. SHAP and LIME are only applied to the Random Forest.

Feature agreement compares the five most influential features from each method using Jaccard similarity. Spearman's rank correlation and Kendall's tau are also used to compare the feature rankings, as suggested by my supervisor.

Stability will be tested using small, plausible changes to selected numerical features. For each method, top-five Jaccard similarity will compare the original and perturbed explanations. Invalid perturbations and records whose predicted class changes will be excluded and counted.

Generation time will be measured for both methods on the same model, records and hardware, using consistent timing boundaries. Repeated measurements, mean and median times will be reported.

My supervisor also recommended a larger sample, so I propose increasing the original 100 records to 1,000–2,000 held-out records. The final size will depend on sampling feasibility, class representation and explanation runtime, subject to supervisor review.

Several methodological decisions are still open and will be settled through investigation and supervisor review:

- whether to keep the official UNSW-NB15 training and testing partitions
- the encoding and scaling methods
- how encoded features are mapped to a common representation for SHAP and LIME
- how missing features and ties are handled in rankings
- the target class, feature ranking convention and sampling strategy
- the size and type of the perturbations
- where the timing boundaries are drawn and how randomness is controlled

SHAP and LIME values do not have the same meaning, so the comparison is based on feature rankings, not raw attribution values. Agreement between the two methods does not by itself show that either explanation is faithful to the model.

## Development roadmap

1. Project setup, requirements, literature review and initial design (in progress)
2. Dataset inspection and preprocessing, after ethics confirmation
3. Model training and classifier evaluation
4. SHAP and LIME explanation components
5. Traffic replay engine and alerting
6. Streamlit dashboard
7. Experimental evaluation and analysis
8. Complete functional testing, critical evaluation and dissertation write-up

The dissertation will be developed alongside the software. The university presentation is scheduled for 15–19 February 2027, and the final submission is due on 19 March 2027 at 11:00 UK time.

## Current status

The project is at an early stage. The repository structure has been set up, but no application code has been written, no models have been trained and no experiments have been run. The ethics form has been submitted for secondary data with no human participants. Dataset-dependent work will begin once supervisor ethics confirmation has been received.

## Repository structure

```text
NIDS-Dashboard/
├── data/              # local dataset files (not committed)
├── docs/              # requirements, design, methodology and progress notes
├── experiments/       # evaluation scripts and configurations
├── notebooks/         # exploratory analysis
├── results/           # experiment outputs
├── src/
│   ├── preprocessing/ # data loading, validation and preprocessing
│   ├── models/        # model training and evaluation
│   ├── replay/        # recorded traffic replay and alerting
│   ├── explainability/ # SHAP and LIME explanations
│   └── dashboard/     # Streamlit interface
├── tests/
├── requirements.txt
└── README.md
```

## Dataset

This project uses the UNSW-NB15 dataset, created by the Cyber Range Lab at UNSW Canberra. The dataset is not included in this repository. The exact dataset distribution and partitions are to be confirmed. After ethics confirmation, download the selected version from its official source and place the files in `data/`. No live network traffic or participant data will be collected.
