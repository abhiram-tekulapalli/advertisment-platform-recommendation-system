import math
import os
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, request
from flask_cors import CORS


MODEL_DIR = Path(__file__).resolve().parent.parent / "model"


def _parse_origins():
    return [
        o.strip()
        for o in os.environ.get(
            "ALLOWED_ORIGINS", "http://127.0.0.1:5500,http://localhost:5500"
        ).split(",")
        if o.strip()
    ]


ALLOWED_ORIGINS = _parse_origins()

app = Flask(__name__)
CORS(app, resources={r"/predict": {"origins": ALLOWED_ORIGINS}})


def _load_artifacts():
    try:
        return (
            joblib.load(MODEL_DIR / "random_forest_model.pkl"),
            joblib.load(MODEL_DIR / "feature_encoders.pkl"),
            joblib.load(MODEL_DIR / "target_encoder.pkl"),
        )
    except Exception as exc:
        raise RuntimeError(
            f"Could not load model artifacts from {MODEL_DIR}. "
            "See README 'Model artifacts' for how to regenerate them."
        ) from exc


rf_model, feature_encoders, target_encoder = _load_artifacts()


def map_age_to_group(age):
    if 18 <= age < 25:
        return "18-25"
    elif 25 <= age < 35:
        return "25-35"
    elif 35 <= age < 45:
        return "35-45"
    elif 45 <= age <= 60:
        return "45-60"
    else:
        raise ValueError("Age out of range")


def map_price_to_category(price):
    # Bands use an exclusive upper bound so fractional values fall in a band
    # rather than into the gap between 9 and 10 (9.99 belongs to "1-9").
    if price < 10:
        return "1-9"
    elif price < 100:
        return "10-99"
    elif price < 1000:
        return "100-999"
    elif price < 10000:
        return "1000-9999"
    elif price < 100000:
        return "10000-99999"
    else:
        raise ValueError("Price out of range")


def map_budget_to_category(budget):
    if budget < 1000:
        return "100-999"
    elif budget < 10000:
        return "1000-9999"
    elif budget < 100000:
        return "10000-99999"
    elif budget < 1000000:
        return "100000-999999"
    else:
        raise ValueError("Budget out of range")


@app.route("/")
def home():
    return "Backend with ML model loaded successfully!"


def read_category(data, key):
    value = str(data[key]).strip()
    if value not in feature_encoders[key].classes_:
        allowed = ", ".join(str(c) for c in feature_encoders[key].classes_)
        raise ValueError(f"Unknown {key}: {value}. Expected one of: {allowed}")
    return value


def read_number(data, key):
    value = data[key]
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{key} must be a number")
    if not math.isfinite(value):
        raise ValueError(f"{key} must be a finite number")
    if value <= 0:
        raise ValueError(f"{key} must be greater than zero")
    return value


@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    try:
        if data.get("product_category") == "Skin Care":
            data["product_category"] = "Skincare"

        if data.get("product_category") == "Apps and Websites":
            data["product_category"] = "App & Websites"

        product_category = read_category(data, "product_category")
        age = read_number(data, "age")
        target_geography = read_category(data, "target_geography")
        brand_awareness = read_category(data, "brand_awareness")
        price = read_number(data, "price")
        budget = read_number(data, "budget")

        age_group = map_age_to_group(age)
        price_category = map_price_to_category(price)
        budget_category = map_budget_to_category(budget)

        input_df = pd.DataFrame(
            [
                {
                    "product_category": product_category,
                    "target_age_group": age_group,
                    "target_geography": target_geography,
                    "brand_awareness": brand_awareness,
                    "price_category": price_category,
                    "budget_category": budget_category,
                }
            ]
        )

        for col in input_df.columns:
            input_df[col] = feature_encoders[col].transform(input_df[col])

        pred_encoded = rf_model.predict(input_df)
        pred_label = target_encoder.inverse_transform(pred_encoded)[0]

        return jsonify({"recommended_platform": str(pred_label)})

    except (KeyError, TypeError, ValueError) as e:
        return jsonify({"error": str(e)}), 400
    except Exception:
        app.logger.exception("prediction failed")
        return jsonify({"error": "Internal error while generating a recommendation"}), 500


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
