

# AMLA Research Protocol

This protocol keeps the project reproducible for a research paper and final-year demonstration. Run every command from the project root.

## 1. Environment

Use a clean Python environment before collecting paper results.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Record the Python version and package versions used for the final run:

```bash
python --version
pip freeze > analysis_results\requirements-lock.txt
```

## 2. Data Placement

Place every evaluation CSV in `data/`. Each dataset must have a clear target column. AMLA target inference checks these names first:

- `target`
- `label`
- `class`
- `y`
- `outcome`

If none exists, AMLA uses the last column as the target for all-dataset infographic generation.

## 3. Meta-Knowledge Base

Seed and train the meta-learner before reporting recommendation performance.

```bash
python main.py --mode seed
```

This refreshes `data/mkb.db` and `models/metalearner.pkl`. Preserve both files with the paper artifacts so the reported results are reproducible.

## 4. Per-Dataset Analysis

Run a single dataset analysis when writing a dataset-specific case study.

```bash
python main.py --mode analyze --file data\sample_dataset.csv --target target --json-output analysis_results\sample_analysis.json
```

The JSON output contains the dataset meta-feature vector, algorithm ranking, confidence, similar historical datasets, and feature-health recommendations.

## 5. Benchmarking

Run algorithm benchmarking before citing model comparison numbers.

```bash
python main.py --mode benchmark --file data\sample_dataset.csv --target target --cv-folds 5 --json-output analysis_results\sample_benchmark.json
```

Use the same `--cv-folds` value across all datasets in the paper. Report weighted F1, accuracy, precision, recall, and standard deviation.

## 6. Infographics

Generate paper-ready visual evidence for every CSV in `data/`.

```bash
python main.py --mode infographics --data-dir data --output-dir analysis_results --cv-folds 5
```

Outputs are grouped by dataset under `analysis_results/<dataset-name>/`. The command also writes `analysis_results/infographic_summary.csv`.

Generated figure families include:

- Dataset overview and dataset statistics
- Confusion matrix and normalized confusion matrix
- Classification report table
- ROC and precision-recall curves when supported
- Learning curves
- Feature importance or coefficient plots when supported
- Prediction confidence and error analysis
- Calibration curves
- Per-class analysis
- Comprehensive model dashboards
- Cross-model comparison plots

## 7. Production Demo

Start the API and dashboard in separate terminals.

```bash
python app.py
streamlit run streamlit_app.py
```

Production-oriented environment variables:

- `API_HOST`: default `0.0.0.0`
- `API_PORT`: default `8000`
- `CORS_ORIGINS`: comma-separated allowed origins
- `MAX_UPLOAD_MB`: default `25`
- `AMLA_API_URL`: Streamlit backend URL, default `http://localhost:8000`
- `AMLA_API_TIMEOUT`: Streamlit request timeout in seconds, default `120`

For public demos, set `CORS_ORIGINS` to the exact Streamlit origin instead of `*`.

## 8. Validation Checklist

Run these before final submission:

```bash
python -m py_compile main.py app.py streamlit_app.py amla\*.py
pytest tests -q
python main.py --mode analyze --file data\sample_dataset.csv --target target --json-output analysis_results\sample_analysis.json
python main.py --mode infographics --data-dir data --output-dir analysis_results --cv-folds 5
```

Expected project evidence:

- Passing test log
- Analysis JSON files
- Benchmark JSON files
- Infographic PNG files
- `analysis_report.txt` per dataset
- `infographic_summary.csv`
- Locked package list from `pip freeze`

## 9. Paper Reporting Notes

When writing the paper, separate these claims:

- Meta-feature extraction methodology: describe the four AMLA layers.
- Recommendation methodology: describe the meta-learner plus similarity-based historical ranking.
- Feature-health advisory: describe weak, redundant, skewed, missing-value, and imbalance checks.
- Empirical results: cite numbers from the generated benchmark JSON/CSV artifacts, not from memory.
- Limitations: current implementation is focused on classification datasets; regression and time-series support are future work.
