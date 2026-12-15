# Student Performance Analysis & Prediction

Data Mining course project — **starter structure only**. No models have been trained and no results are provided yet.

## Objective
Analyze student performance, predict pass/fail, discover association rules and identify unusual patterns.

## Dataset
Use the Portuguese subject file `student-por.csv` from the [UCI Student Performance dataset](https://archive.ics.uci.edu/dataset/320/student+performance). Download and extract the original dataset into `data/raw/`. See [data/README.md](data/README.md).

## Repository structure
```text
student-performance-data-mining/
├── data/
│   ├── README.md
│   ├── raw/
│   └── processed/
├── notebooks/
│   ├── 01_data_preprocessing.ipynb
│   ├── 02_exploratory_data_analysis.ipynb
│   ├── 03_classification.ipynb
│   ├── 04_association_rule_mining.ipynb
│   ├── 05_anomaly_detection.ipynb
│   └── 06_results_and_conclusions.ipynb
├── outputs/
│   ├── figures/
│   └── results/
├── docs/
│   ├── report_outline.md
│   └── presentation_outline.md
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting started
From the repository root:

```bash
python -m venv .venv
# Activate the virtual environment for your operating system.
python -m pip install -r requirements.txt
jupyter lab
```

Alternatively, open each notebook in Google Colab, install the requirements, and make the repository data available in the session. Adjust paths if the notebook working directory is not the repository root.

## Workflow
Run notebook 01 first to prepare the shared cleaned dataset. Notebooks 02–05 can then be developed independently. Run notebook 06 after the others are complete. Use the same target definition and document any changes.

## Requirements coverage
| Course requirement | Notebook |
| --- | --- |
| Missing values, duplicates, cleaning and transformations | 01 |
| Statistical analysis and visualizations | 02 |
| Two classifiers, train/test split, tuning and evaluation | 03 |
| Apriori, itemsets, support, confidence, lift and visualization | 04 |
| Anomaly detection and visualization | 05 |
| Comparison, interpretation and conclusions | 06 |

## Team responsibilities (suggested)
| Member | Responsibility |
| --- | --- |
| 1 | Preprocessing, EDA, classification and tuning |
| 2 | Association rules, anomaly detection and integration |
| 3 | Report and methodology documentation |
| 4 | Presentation and figure selection |
| 5 | Results interpretation and requirements review |
| 6 | Reproducibility testing and discussion preparation |

All members should contribute and understand the project.

## Methodology guardrails
- Define Pass as G3 >= 10, Fail otherwise (project definition).
- For early prediction, exclude G1, G2 and G3 from the classifier inputs.
- Fit learned preprocessing and tune models using training data only.
- Keep the test set held out until final evaluation.
- Association rules show associations, not causation; anomaly flags do not prove errors.

## Status
Starter notebooks and documentation outlines only. Implementation, dataset download, results and final deliverables are pending.
