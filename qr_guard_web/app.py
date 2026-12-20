import streamlit as st
import cv2
import numpy as np
from PIL import Image
from urllib.parse import urlparse

st.set_page_config(
    page_title="QR Guard",
    page_icon="🛡️",
    layout="centered"
)

st.title("🛡️ QR Guard")
st.subheader("Scan a QR code")
st.write("Upload a QR image. QR Guard checks the destination without opening it.")

uploaded_file = st.file_uploader(
    "Choose a QR image",
    type=["png", "jpg", "jpeg", "webp"]
)


def check_url(url):
    text = url.strip()
    lower = text.lower()

    if lower.startswith("upi://"):
        return "LOW RISK", "This is a UPI payment QR code. Verify the receiver before paying."

    if not lower.startswith(("http://", "https://")):
        return "REVIEW", "This QR does not contain a normal website URL."

    parsed = urlparse(text)
    domain = parsed.netloc.lower().replace("www.", "")

    suspicious_words = [
        "login", "verify", "secure", "update",
        "account", "payment", "wallet", "claim",
        "free", "prize", "bonus"
    ]

    suspicious_domains = [
        ".tk", ".ml", ".ga", ".cf", ".gq",
        "bit.ly", "tinyurl.com", "ngrok"
    ]

    if domain in ["github.com", "google.com", "youtube.com"]:
        return "LOW RISK", "This is a well-known website domain. Still verify the page before entering information."

    if any(word in lower for word in suspicious_words):
        return "HIGH RISK", "The URL contains words commonly used in phishing links."

    if any(item in domain for item in suspicious_domains):
        return "HIGH RISK", "The domain or URL-shortener may hide the final destination."

    if parsed.scheme == "https":
        return "LOW RISK", "The website uses HTTPS. Check the domain carefully before opening it."

    return "REVIEW", "The URL needs manual verification before opening."


if uploaded_file is not None:
    image = Image.open(uploaded_file).convert("RGB")
    st.image(image, caption="Uploaded QR code", use_container_width=True)

    image_array = np.array(image)
    detector = cv2.QRCodeDetector()

    decoded_text, points, _ = detector.detectAndDecode(image_array)

    if not decoded_text:
        st.error("QR code could not be detected.")
        st.info("Try a clear, well-lit QR image.")
    else:
        st.success("QR code detected successfully.")

        st.write("Decoded content:")
        st.code(decoded_text)

        risk, message = check_url(decoded_text)

        st.subheader("Final prediction")

        if risk == "HIGH RISK":
            st.error(f"🔴 {risk}")
        elif risk == "LOW RISK":
            st.success(f"🟢 {risk}")
        else:
            st.warning(f"🟡 {risk}")

        st.write(message)

        if risk == "HIGH RISK":
            st.warning("Do not open this QR destination or enter personal information.")
        elif risk == "LOW RISK":
            st.info("You may continue, but verify the website and receiver before proceeding.")
        else:
            st.info("Check the destination manually before opening it.")
