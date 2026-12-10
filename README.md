# Platform-Based Advertisement Recommendation System

<p align="center">
  <img src="assets/readme_assets/header.svg" alt="Platform-Based Advertisement Recommendation System" width="100%" />
</p>

<p align="center">
  <a href="https://python.org"><img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"></a>
  <a href="https://scikit-learn.org"><img src="https://img.shields.io/badge/Scikit--Learn-1.6.1-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white" alt="Scikit-Learn"></a>
  <a href="https://pandas.pydata.org"><img src="https://img.shields.io/badge/Pandas-3.0-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="Pandas"></a>
  <a href="https://numpy.org"><img src="https://img.shields.io/badge/NumPy-2.5-013243?style=for-the-badge&logo=numpy&logoColor=white" alt="NumPy"></a>
  <a href="https://flask.palletsprojects.com"><img src="https://img.shields.io/badge/Flask-3.1-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge" alt="License"></a>
</p>

---

## 🎯 Overview

The **Platform-Based Advertisement Recommendation System** is a machine learning project designed to recommend the most suitable advertising platform based on business and audience characteristics. The system analyzes factors such as product category, target audience, geography, brand awareness, product price range, and advertising budget to predict the most effective advertising platform.

This repository ships the **serving half** of the project: a trained Random Forest (committed as `model/*.pkl`) behind a small Flask API, plus a static frontend. The dataset generation, training and evaluation code referenced in earlier drafts is **not part of this repository** — see [Model artifacts](#-model-artifacts) for what that means and how to regenerate it if you have the notebooks.

---

## 📋 Problem Statement

Businesses often struggle to choose the right advertising platform due to the large number of available marketing channels. Selecting an inappropriate platform can lead to inefficient budget utilization and reduced campaign effectiveness. This project provides a **data-driven recommendation system** that assists businesses in selecting the most suitable advertising platform.

---

## ✨ Features

**This repository contains the inference service, not the training pipeline.** The features below describe what the shipped code does.

| Feature | Description |
|---------|-------------|
| 🎯 **Platform Recommendation** | Random Forest classifying one of 10 platforms from 6 business inputs |
| 🌲 **Random Forest Engine** | 200-tree classifier, committed as `model/random_forest_model.pkl` |
| 🔧 **Ordinal Feature Encoding** | `LabelEncoder` per input column (not one-hot, no scaling) |
| 🔢 **Input Validation** | Range checks for age, price and budget; unknown categories rejected with a 400 |
| 🛡️ **CORS Allowlist** | `/predict` only accepts origins listed in `ALLOWED_ORIGINS` |
| 📦 **Small Surface** | Flask API + a single static `index.html` / `script.js` frontend |

---

## 📊 Dataset

Since no publicly available dataset exists for platform-level advertisement recommendation, a **custom synthetic dataset** was generated using domain-inspired business rules.

| Characteristic | Value |
|----------------|-------|
| **Records** | ~10,500 |
| **Input Features** | 6 |
| **Target Classes** | 10 platforms |

### Features Used

1. **Product Category** — Type of product being advertised
2. **Target Audience** — Demographic segment
3. **Geography** — Target region/country
4. **Brand Awareness** — Current brand recognition level
5. **Product Price Range** — Pricing tier
6. **Advertising Budget** — Allocated marketing spend

### Target Platforms

The system predicts one of 10 platforms:
- Social Media: Facebook, Instagram, YouTube
- Search Engines
- Influencer Marketing
- OTT: Netflix, Amazon Prime, Disney+
- Cable Networks
- Newspaper

---

## 🏗️ Project Structure

```
advertisment-platform-recommendation-system/
├── backend/
│   └── app.py               # Flask API: loads pickles, serves POST /predict
├── frontend/
│   ├── index.html           # Single-page UI
│   └── js/script.js         # Calls the API, renders the recommendation
├── model/
│   ├── random_forest_model.pkl
│   ├── feature_encoders.pkl
│   └── target_encoder.pkl
├── assets/readme_assets/    # README banner SVGs
├── requirements.txt
└── README.md
```

There is no `src/`, `notebooks/` or `data/` directory in this repository. If you add the training notebooks, keep them out of `model/` so the serving path stays unchanged.

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- pip

### Run the API

```bash
# Clone the repository
git clone https://github.com/abhiram-tekulapalli/advertisment-platform-recommendation-system.git
cd advertisment-platform-recommendation-system

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install the pinned dependencies
pip install -r requirements.txt

# Start the API (listens on http://127.0.0.1:5000)
python backend/app.py
```

### Run the frontend

Serve `frontend/` on port 5500 (the default allowed CORS origin):

```bash
python -m http.server 5500 --directory frontend
```

Then open `http://127.0.0.1:5500/`. If you host the API elsewhere, set `window.API_BASE_URL` before `js/script.js` loads and add your frontend origin to `ALLOWED_ORIGINS`.

### Example request

```bash
curl -X POST http://127.0.0.1:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"product_category":"Electronics","age":24,"target_geography":"India","brand_awareness":"New","price":4999,"budget":250000}'
```

Returns `{"recommended_platform": "..."}`. Invalid categories or out-of-range numbers return HTTP 400 with an explanatory message.

---

## 📦 Model artifacts

The three files in `model/` were trained **outside this repository**. Two consequences worth knowing before you rely on them:

- **Pinned by version.** They were produced with `scikit-learn 1.6.1`. Loading them under a different scikit-learn version emits `InconsistentVersionWarning` and can change predictions, so `requirements.txt` pins the exact versions used to verify this repo (Python 3.11+, pandas 3.0.5, numpy 2.5.2). Do not loosen `scikit-learn` without retraining.
- **No committed scores.** The training and evaluation scripts are not in this repository, so this README does not report an accuracy figure. The 92.3% and 94.8% numbers in earlier drafts were not reproducible from the code here and have been removed.

---

## 📈 Model

| Property | Value |
|----------|-------|
| Algorithm | `RandomForestClassifier`, 200 trees |
| Target classes | 10 platforms |
| Input encoding | `LabelEncoder` per column, no scaling |
| Trained with | scikit-learn 1.6.1 |

Held-out accuracy and F1 are deliberately not listed: the evaluation code is not in this repository. If you regenerate the model, commit the evaluation output alongside it and cite the path here.

---

## 🛠️ Technologies

<div align="center">

| Category | Tools |
|----------|-------|
| **Language** | Python 3.11+ |
| **Serving** | Flask, flask-cors |
| **ML Runtime** | scikit-learn 1.6.1, pandas, numpy, joblib |
| **Frontend** | Plain HTML, CSS and JavaScript |

</div>

---

## 📄 License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.

---

<p align="center">
  <img src="assets/readme_assets/footer.svg" alt="Footer" width="100%" />
</p>