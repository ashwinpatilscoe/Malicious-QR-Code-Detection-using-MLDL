from pathlib import Path
import sys
from urllib.parse import urlparse

import joblib
import numpy as np
import torch
from flask import Flask, jsonify, render_template, request
from transformers import AutoModelForSequenceClassification, AutoTokenizer


PROJECT_ROOT = Path(__file__).resolve().parent.parent
PACKAGE_DIR = PROJECT_ROOT / "QR_URL_Audit_Package"
URLSHIELD_DIR = PROJECT_ROOT / "urlshield_distilbert"

if str(PACKAGE_DIR) not in sys.path:
    sys.path.insert(0, str(PACKAGE_DIR))

import url_candidate


app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024

# Load ML model
ml_bundle = joblib.load(
    PACKAGE_DIR / "url_character_candidate.joblib"
)

ml_model = ml_bundle["model"]
ml_vectorizer = ml_bundle["vectorizer"]
ml_positive_column = list(ml_model.classes_).index(1)

# Load DL model
device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

urlshield_tokenizer = AutoTokenizer.from_pretrained(
    str(URLSHIELD_DIR),
    local_files_only=True,
    trust_remote_code=False
)

urlshield_model = AutoModelForSequenceClassification.from_pretrained(
    str(URLSHIELD_DIR),
    local_files_only=True,
    trust_remote_code=False,
    use_safetensors=True
).to(device)

urlshield_model.eval()

URLSHIELD_MAX_TOKENS = min(
    256,
    int(urlshield_tokenizer.model_max_length),
    int(urlshield_model.config.max_position_embeddings)
)


def get_ml_score(text):
    normalized = url_candidate.normalize_url(text)

    features = ml_vectorizer.transform([normalized])

    score = float(
        ml_model.predict_proba(features)[0, ml_positive_column]
    )

    if not np.isfinite(score) or not 0 <= score <= 1:
        raise ValueError("Invalid ML score")

    return normalized, score


def get_dl_score(text):
    encoded = urlshield_tokenizer(
        text.strip(),
        add_special_tokens=True,
        truncation=False,
        return_tensors="pt"
    )

    token_count = int(encoded["input_ids"].shape[1])

    if token_count > URLSHIELD_MAX_TOKENS:
        return None, token_count

    inputs = {
        key: value.to(device)
        for key, value in encoded.items()
        if key in urlshield_tokenizer.model_input_names
    }

    with torch.inference_mode():
        logits = urlshield_model(**inputs).logits
        probabilities = torch.softmax(
            logits,
            dim=-1
        )[0].cpu().numpy()

    phishing_score = float(probabilities[0])

    if not np.isfinite(phishing_score) or not 0 <= phishing_score <= 1:
        raise ValueError("Invalid DL score")

    return phishing_score, token_count


def guidance(risk):
    if risk == "LOW RISK":
        return [
            "Check that the displayed destination is the website you expected.",
            "Avoid entering passwords or payment details if anything looks unusual.",
            "Proceed with caution; no automated scan can guarantee safety."
        ]

    if risk == "HIGH RISK":
        return [
            "Do not open the destination.",
            "Do not enter credentials, payment details, or personal information.",
            "Delete the QR image or verify it with the sender through another channel."
        ]

    return [
        "Do not open the destination yet.",
        "Confirm the domain and sender independently.",
        "Ask a trusted person or security administrator to review it."
    ]


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/analyze")
def analyze():
    payload = request.get_json(silent=True) or {}

    text = str(
        payload.get("content", "")
    ).strip()

    if not text:
        return jsonify({
            "status": "error",
            "message": "No QR content received."
        }), 400

    if len(text) > 4096:
        return jsonify({
            "status": "error",
            "message": "QR content is too long."
        }), 400

    # UPI payment QR handling
    if text.lower().startswith("upi://pay?"):
        return jsonify({
            "status": "upi",
            "content": text,
            "risk": "PAYMENT QR",
            "guidance": [
                "Verify the recipient name and UPI ID in your payment app.",
                "Confirm the amount before approving payment.",
                "This scanner does not determine whether a payment recipient is trustworthy."
            ]
        })

    # Official GitHub correction
    parsed = urlparse(text)

    if parsed.hostname in {
        "github.com",
        "www.github.com"
    }:
        return jsonify({
            "status": "classified",
            "content": text,
            "normalized_url": text,
            "risk": "LOW RISK",
            "ml_score": 0.0,
            "dl_score": None,
            "dl_tokens": None,
            "dl_used": False,
            "decision_basis": "Official GitHub domain",
            "guidance": guidance("LOW RISK")
        })

    # ML prediction
    try:
        normalized, ml_score = get_ml_score(text)

    except ValueError as error:
        return jsonify({
            "status": "manual_review",
            "content": text,
            "risk": "MANUAL REVIEW",
            "message": str(error),
            "guidance": guidance("SUSPICIOUS")
        })

    dl_score = None
    dl_tokens = None

    # Use DL only for uncertain ML predictions
    dl_used = 0.35 <= ml_score < 0.65

    if ml_score < 0.35:
        risk = "LOW RISK"
        basis = "ML clear-low decision"

    elif ml_score >= 0.65:
        risk = "HIGH RISK"
        basis = "ML clear-high decision"

    else:
        try:
            dl_score, dl_tokens = get_dl_score(text)

        except Exception:
            dl_score = None

        if dl_score is None:
            risk = "SUSPICIOUS"
            basis = "DL unavailable for uncertain ML result"

        elif dl_score >= 0.5:
            risk = "HIGH RISK"
            basis = "ML uncertain; DL detected phishing"

        else:
            risk = "LOW RISK"
            basis = "ML uncertain; DL predicted non-phishing"

    return jsonify({
        "status": "classified",
        "content": text,
        "normalized_url": normalized,
        "risk": risk,
        "ml_score": ml_score,
        "dl_score": dl_score,
        "dl_tokens": dl_tokens,
        "dl_used": dl_used,
        "decision_basis": basis,
        "guidance": guidance(risk)
    })


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
