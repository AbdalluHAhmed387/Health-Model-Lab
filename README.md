# Health Model Lab

**[Try the live demo](https://health-model-lab.abdalluh-ahm-8096.chatgpt.site/)** · [Heart survey](https://health-model-lab.abdalluh-ahm-8096.chatgpt.site/heart.html) · [Test results](https://github.com/AbdalluHAhmed387/Health-Model-Lab/actions)

Try changing the blood sugar reading in the simulator, then run it again. You can see how the predicted label and estimated hospital stay change, and which inputs mattered most. Choose **شرح بالعربي** for explanations in Egyptian Arabic.

I built the simulator using 30,000 fictional records I generated in Python. The generator picks a condition first, then draws measurements for that condition. That makes it possible to test how well a model learns the rules I wrote, including what happens when I change those rules.

The heart survey uses a different source. It classifies whether someone reported a previous heart attack in the 2022 BRFSS survey. Neither experiment is suitable for medical decisions. Use fictional inputs only.

## Results

| Task | Held-out result | What to keep in mind |
|---|---|---|
| Seven simulated conditions | 88.09% accuracy, 82.60% macro F1 | Accuracy fell to 84.35% when the simulated groups overlapped more. |
| Simulated hospital stay | 1.55 days mean absolute error | Predicting the same median stay for everyone gave 1.83 days. |
| Heart attack history | 0.884 ROC AUC, 51.08% recall | The model missed almost half of the positive responses in held-out states. |

![Interactive simulation and explanation](preview-1360.png)

[Mobile preview](preview-390.png) · [65 MLflow runs](experiments.csv) · [Heart model comparison](comparison.csv) · [Lab benchmark](lab.json)

## Quick start

Extract the entire project. With Python 3.13 installed, double-click Run.cmd on Windows. Alternatively run the following in a fresh environment.

    python -m pip install -r requirements.txt
    python -m uvicorn main:app --host 127.0.0.1 --port 8746

Open http://127.0.0.1:8746/ and choose **شرح بالعربي** for Egyptian Arabic explanations inside the simulator. Each question mark explains a measurement. Technical details reveals signed TreeSHAP contributions, including two automatically calculated features. The interface uses raw class scores for the technical view, not percentage-point effects. A1C background is available from [NIDDK](https://www.niddk.nih.gov/health-information/diagnostic-tests/a1c-test). Use the sample values because the source generator does not document units for all inputs.

## Architecture

- FastAPI serves the frontend, validates inputs and exposes OpenAPI documentation at /docs. Lightweight SQLite databases store aggregate counters and marginal histograms, without individual profiles.
- **Web edition** uses export_web.py to convert the fitted trees for local browser inference. Run python export_web.py ../static-demo after installing dev.txt, then python -m http.server 8747 --bind 127.0.0.1 --directory ../static-demo. It requires no Python service after export. Counters and drift bins remain in this browser. The model parameters are downloadable by anyone with access to this edition. The CSV reader supports the supplied template and simple comma-separated fields.
- **Parity** uses parity.py against the local static edition. On 30 seeded profiles, the maximum absolute difference in model outputs and SHAP terms versus Python was below 1e-12.
- **Local checks** passed 19 tests and Chromium browser flows at widths 390 and 1360 for both editions. The Docker build has not been tested locally.

## MLflow and input monitoring

Install dev.txt. Run python tracking.py to populate a fresh local MLflow file store from benchmark.json and lab.json. It imports 65 logged runs across three experiments. Reimporting creates another set. Review the included experiments.csv without installing MLflow. To log new results after training, set TRACK_RUNS=1 before running either training script. Set MLFLOW_TRACKING_URI to use your own tracking server. The included skinny distribution is the logging client, not the full UI.

The Monitoring tab compares manually submitted simulator profiles against reference.json from 19,200 training examples. Run python reference.py to rebuild it. Population stability index uses training quintile bins or binary buckets with half-count smoothing. No scores appear below 100 submissions. A PSI of 0.20 triggers a review indicator by design. The cumulative histogram has no time window. This detects shifts in submitted inputs, not accuracy changes. The heart survey tracks usage only. Neither task collects real outcomes. Automatic examples do not increment simulator histograms.


## Synthetic lab
[Healthcare Risk Factors Dataset](https://www.kaggle.com/datasets/abdallaahmed77/healthcare-risk-factors-dataset) by abdallaahmed77. The adapted generator reproduces every published value and missing cell with seed 42 and round-trip float parsing. The simulator selects a label first and then draws measurements and length of stay from label-dependent distributions. This is a test of learned simulation rules only. Never use these outputs for diagnosis or treatment.

### Reproduction

From this folder in an isolated Python 3.13 environment:

    python -m pip install -r dev.txt
    python generator.py sample.csv
    python train_lab.py sample.csv

The optional training argument also accepts the Kaggle ZIP. The script verifies exact equality with the generator. Without an argument it regenerates the same data. Run training offline, then restart the server. The training script expects the winning family to be LightGBM and stops if a different family wins. GET /api/lab exposes the field names, simulation bounds, raw group aggregates and benchmark. POST /api/lab accepts a numeric object with exactly the 15 input fields and returns both outputs with TreeSHAP. No lab profiles are stored.

### Evaluation

A shared seeded split reserves 19,200 training, 4,800 validation and 6,000 test records. The classifier excludes missing labels within each partition. Both tasks omit both targets, gender (random independent draw), notes and noise. Numerical nulls use training medians. Negative activity, stress, diet and triglycerides are floored at zero and oxygen saturation capped at 100. The model adds a glucose interaction with HbA1c and a triglyceride/cholesterol ratio. The dashboard shows original uncorrected data means.

The validation comparison covers a linear baseline, random forest and four LightGBM settings per task. Macro F1 selects the classifier and mean absolute error selects the regressor. All scores and class counts are in lab.json. Each synthetic stress run uses 6,000 new records from seed 409. The shifted variant draws measurements 25% closer to their overall mean and adds Gaussian noise with standard deviation 20% of each column's standard deviation. No real patient validation was performed.

| Sample | Accuracy | Macro F1 | Stay MAE (days) | Stay R² |
|---|---:|---:|---:|---:|
| Holdout | 88.09% | 0.826 | 1.545 | 0.304 |
| New seed | 87.80% | 0.824 | 1.556 | 0.299 |
| Shifted | 84.35% | 0.783 | 1.602 | 0.281 |

The classifier identified 115 of 236 synthetic Cancer records. The regression baseline predicts the training median and has 1.831 days MAE. SHAP explains raw class scores and stay days, including engineered features. These contributions do not demonstrate causality.

### Check both applications

With the server running and dev dependencies plus Chrome installed:

    python -m unittest -v test_api test_model test_lab
    python browser_test.py



## Heart survey model

The target is the survey response `HadHeartAttack`. The score does not forecast future events.

## Heart survey setup

Extract the full archive and double-click Run.cmd on Windows with Python 3.13 installed. Open http://127.0.0.1:8746/ or /docs. For manual setup in a Python 3.13 environment:

    python -m pip install -r requirements.txt
    python -m uvicorn main:app --host 127.0.0.1 --port 8746

Optional Docker setup (not tested locally):

    docker build -t pulse .
    docker run --rm -p 127.0.0.1:8746:8743 pulse

The local FastAPI service stores aggregate usage counters only in SQLite. No authentication or public hosting is configured. GET /api/model reports the selected model and its acceptance schema. POST /api/predict takes 11 string values as a JSON object. POST /api/batch takes UTF-8 CSV matching web/example.csv with Content-Length, up to 256,000 bytes and 1,000 rows.

## Reproduce the experiment

Download 2022/heart_2022_with_nans.csv from [Kaggle](https://www.kaggle.com/datasets/kamilpytlak/personal-key-indicators-of-heart-disease). Its SHA-256 is in model.json. In a fresh environment from this directory:

    python -m pip install -r dev.txt
    python train.py path/to/heart_2022_with_nans.csv

Training overwrites model.json, scores.bin and benchmark.json. Restart the server afterwards. The comparison CSV summarizes this particular run.

### Design

- Keep complete cases on the 11 predictors, label and state only. This retains 390,350 of 445,132 rows. Missingness may bias the sample. For the binary diabetes input, only an unqualified Yes counts as 1. Pregnancy-only and borderline responses count as 0.
- Keep states disjoint. Train on 252,511 records, validate on 68,092 and test on 69,747. GroupShuffleSplit uses seed 42. State never enters the feature vector. No synthetic rows, label-derived inputs, data-dependent imputation or oversampling.
- Fit one-hot encoders separately inside three GroupKFold training folds. Rank hyperparameters by mean fold average precision (AP). Refit one configuration per family on training states only. Evaluate 26 equally weighted soft-voting subsets on validation states. Rank families and blends by validation AP. Optimize each threshold for validation F1. Lock choices before scoring the shared test states. Inspect benchmark.json for all fold scores, configurations, voting combinations and thresholds.
- The previous app used a cleaned subset from this same survey and a similar geographical split. The test states are isolated within this experiment but are not a new independent external study. Respondent IDs are unavailable to check repeat respondents. Simultaneously reported conditions may follow the event. No survey weights or prospective time split were used.
- Enumerate every supported profile and store the winning estimator's scores in a compact little-endian float64 table. Verify validation and test scores within 1e-7 and identical test labels. The server checks the table digest. The score difference for a field compares the current profile with replacing just that value by its training mode. This is descriptive, non-additive and non-causal.

## Verification

With the server running, in a second terminal with dev dependencies and Chrome installed:

    python -m unittest -v test_api test_model test_lab
    python browser_test.py

The test suite covers category validation, table indexing, selection consistency, disjoint states, concurrent requests, damaged CSV files, batch parity and the browser flow at 390 and 1360 px.
## Locked results

Selected **Ensemble** (LightGBM, CatBoost). Sorted by validation AP. The remaining performance columns are held-out scores.

| Model | Validation AP | Test AP | ROC AUC | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Ensemble | 0.4163 | 0.4142 | 0.8843 | 0.4493 | 0.5108 | 0.4781 |
| LightGBM | 0.4156 | 0.4143 | 0.8841 | 0.4482 | 0.5124 | 0.4781 |
| CatBoost | 0.4149 | 0.4130 | 0.8837 | 0.4541 | 0.5051 | 0.4783 |
| XGBoost | 0.4148 | 0.4145 | 0.8833 | 0.4624 | 0.4906 | 0.4761 |
| Forest | 0.4093 | 0.4093 | 0.8820 | 0.4588 | 0.4992 | 0.4781 |
| Logistic | 0.4079 | 0.4083 | 0.8819 | 0.4652 | 0.4841 | 0.4745 |


