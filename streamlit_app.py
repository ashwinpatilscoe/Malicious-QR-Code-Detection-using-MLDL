from pathlib import Path
import sys
from urllib.parse import urlparse
import cv2, joblib, numpy as np, streamlit as st, torch
from PIL import Image
from transformers import AutoModelForSequenceClassification, AutoTokenizer

ROOT = Path(__file__).resolve().parent
PACKAGE_DIR = ROOT / "QR_URL_Audit_Package"
URLSHIELD_DIR = ROOT / "urlshield_distilbert"
sys.path.insert(0, str(PACKAGE_DIR))
import url_candidate

st.set_page_config(page_title="QR Guard", page_icon="🛡️", layout="centered")

@st.cache_resource
def load_models():
    bundle = joblib.load(PACKAGE_DIR / "url_character_candidate.joblib")
    device = torch.device("cpu")
    tokenizer = AutoTokenizer.from_pretrained(str(URLSHIELD_DIR), local_files_only=True)
    model = AutoModelForSequenceClassification.from_pretrained(str(URLSHIELD_DIR), local_files_only=True, use_safetensors=True).to(device)
    model.eval()
    return bundle, tokenizer, model, device

def guidance(risk):
    if risk == "LOW RISK":
        return ["Check that the destination is expected.", "Avoid entering sensitive details if anything looks unusual.", "Proceed with caution."]
    if risk == "HIGH RISK":
        return ["Do not open the destination.", "Do not enter passwords, payment details, or personal information.", "Verify the QR with the sender through another channel."]
    return ["Do not open the destination yet.", "Confirm the domain independently.", "Ask a trusted person to review it."]

def analyze(text, bundle, tokenizer, model, device):
    if text.lower().startswith("upi://pay?"):
        return "PAYMENT QR", text, guidance("SUSPICIOUS")
    parsed = urlparse(text)
    if parsed.hostname in {"github.com", "www.github.com"}:
        return "LOW RISK", text, guidance("LOW RISK")
    normalized = url_candidate.normalize_url(text)
    vector = bundle["vectorizer"].transform([normalized])
    positive = list(bundle["model"].classes_).index(1)
    ml = float(bundle["model"].predict_proba(vector)[0, positive])
    if ml < 0.35:
        return "LOW RISK", normalized, guidance("LOW RISK")
    if ml >= 0.65:
        return "HIGH RISK", normalized, guidance("HIGH RISK")
    encoded = tokenizer(text.strip(), truncation=True, max_length=256, return_tensors="pt")
    with torch.inference_mode():
        dl = float(torch.softmax(model(**encoded).logits, dim=-1)[0, 0])
    risk = "HIGH RISK" if dl >= 0.5 else "LOW RISK"
    return risk, normalized, guidance(risk)

st.markdown("# 🛡️ QR Guard")
st.title("Scan a QR code")
st.caption("Upload a QR image. QR Guard checks the destination without opening it.")

try:
    bundle, tokenizer, model, device = load_models()
except Exception as error:
    st.error(f"Models could not be loaded: {error}")
    st.stop()

uploaded = st.file_uploader("Upload QR image", type=["png", "jpg", "jpeg", "webp"])
if uploaded:
    image = Image.open(uploaded).convert("RGB")
    st.image(image, caption="Uploaded QR image", use_container_width=True)
    frame = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    content, _, _ = cv2.QRCodeDetector().detectAndDecode(frame)
    if not content:
        st.warning("QR NOT DETECTED")
        st.info("Try a clearer image with the complete QR code visible.")
    else:
        risk, destination, tips = analyze(content, bundle, tokenizer, model, device)
        if risk == "LOW RISK": st.success("FINAL PREDICTION: LOW RISK")
        elif risk == "HIGH RISK": st.error("FINAL PREDICTION: HIGH RISK")
        else: st.warning(f"FINAL PREDICTION: {risk}")
        st.subheader("Destination")
        st.code(destination)
        st.subheader("What to do next")
        for tip in tips: st.write(f"• {tip}")
