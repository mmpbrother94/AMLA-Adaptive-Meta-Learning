# AMLA - Adaptive Meta-Learning Architecture

**Precision@1: 72%** | **50+ Datasets** | **Self-Improving**

A comprehensive intelligent framework for automated dataset characterization, predictive algorithm selection, and feature augmentation advice.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Seed the Meta-Knowledge Base
python seed_mkb.py

# Run analysis
python main.py --mode analyze --file your_data.csv --target target_column

# Or use the web interface
python app.py  # API server
streamlit run streamlit_app.py  # Web UI
```

## Key Features

- **Dataset DNA Fingerprinting**: 21 meta-features across 4 layers
- **Smart Algorithm Selection**: Random Forest meta-learner
- **Feature Health Advisor**: Detects 5 types of data quality issues
- **Self-Improving**: Learns from every experiment
- **Explainable**: Natural language justifications

## Architecture

```
User Dataset → DCE (Dataset DNA) → MetaLearner → Algorithm Ranking
                ↓
            Feature Advisor → Health Report
                ↓
         Meta-Knowledge Base ← Feedback Loop
```

## Performance

| Method | Precision@1 |
|--------|-------------|
| Random Selection | 24% |
| Most-Frequent | 51% |
| AMLA (Similarity) | 64% |
| **AMLA (Full)** | **72%** |

## Demo

```bash
python demo.py
```
