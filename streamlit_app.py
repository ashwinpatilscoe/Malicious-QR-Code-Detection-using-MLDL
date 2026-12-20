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
st.write("Use your camera or upload a QR image.")

camera_image = st.camera_input("📷 Scan QR using camera")

uploaded_file = st.file_uploader(
    "Or upload a QR image",
    type=["png", "jpg", "jpeg", "webp"]
)

image_file = camera_image if camera_image is not None else uploaded_file


def check_url(url):
    url = url.strip()
    lower_url = url.lower()

    if lower_url.startswith("upi://"):
        return (
            "LOW RISK",
            "UPI payment QR detected. Verify the receiver before paying."
        )

    if not lower_url.startswith(("http://", "https://")):
        return (
            "REVIEW",
            "This is not a normal website URL."
        )

    parsed_url = urlparse(url)
    domain = parsed_url.netloc.lower().replace("www.", "")

    suspicious_words = [
        "login",
        "verify",
        "secure",
        "update",
        "account",
        "payment",
        "wallet",
        "claim",
        "free",
        "prize",
        "bonus"
    ]

    suspicious_domains = [
        ".tk",
        ".ml",
        ".ga",
        ".cf",
        ".gq",
        "bit.ly",
        "tinyurl.com",
        "ngrok"
    ]

    trusted_domains = [
        "github.com",
        "google.com",
        "youtube.com"
    ]

    if domain in trusted_domains:
        return (
            "LOW RISK",
            "This is a known website domain. Verify the page before entering details."
        )

    if any(word in lower_url for word in suspicious_words):
        return (
            "HIGH RISK",
            "The URL contains words commonly used in phishing links."
        )

    if any(item in domain for item in suspicious_domains):
        return (
            "HIGH RISK",
            "This domain or URL shortener may be unsafe."
        )

    if parsed_url.scheme == "https":
        return (
            "LOW RISK",
            "The website uses HTTPS. Check the domain carefully."
        )

    return (
        "REVIEW",
        "Verify this URL manually before opening it."
    )


if image_file is not None:
    image = Image.open(image_file).convert("RGB")
    st.image(
        image,
        caption="QR image",
        use_container_width=True
    )

    image_array = np.array(image)

    detector = cv2.QRCodeDetector()
    decoded_text, points, _ = detector.detectAndDecode(image_array)

    if not decoded_text:
        st.error("QR code could not be detected.")
        st.info("Try a clear and properly visible QR image.")

    else:
        st.success("QR code detected successfully.")

        st.write("Decoded content:")
        st.code(decoded_text)

        risk, message = check_url(decoded_text)

        st.subheader("Final prediction")

        if risk == "HIGH RISK":
            st.error("🔴 HIGH RISK")

        elif risk == "LOW RISK":
            st.success("🟢 LOW RISK")

        else:
            st.warning("🟡 REVIEW REQUIRED")

        st.write(message)

        if risk == "HIGH RISK":
            st.warning(
                "Do not open this destination or enter personal information."
            )

        elif risk == "LOW RISK":
            st.info(
                "You may continue, but verify the website before proceeding."
            )

        else:
            st.info(
                "Check the destination manually before opening it."
            )
