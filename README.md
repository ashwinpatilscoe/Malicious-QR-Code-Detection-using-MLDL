# Malicious QR Code Detection using ML/DL

QR Guard is a security project that reads the content of a QR code and estimates whether its destination is safe, suspicious, or high risk. The application checks the destination **before** the user opens it.

## Main features

- QR-code scanning through the Flask web interface
- QR-image upload support
- ML URL classification using a character-level URL model
- DL URL classification using the URLShield DistilBERT model for uncertain ML results
- UPI payment QR handling with receiver-verification guidance
- Risk labels: **LOW RISK**, **HIGH RISK**, and **MANUAL REVIEW**
- Safety guidance after every prediction

## Project structure

```text
QR_URL_Audit_Package/   ML model, vectorizer, and URL utilities
qr_guard_web/           Flask backend and browser interface
urlshield_distilbert/   Local URLShield tokenizer and model files
streamlit_app.py        Streamlit application
```

## How the system works

1. The user scans a QR code or uploads a QR image.
2. The QR content is decoded locally in the browser or application.
3. The URL is normalized and sent to the classifier.
4. The ML model gives the first risk score.
5. The DL model is used when the ML result is uncertain.
6. QR Guard displays the final prediction and safety instructions.

## Run the Flask website locally

Activate the virtual environment and run:

```powershell
python qr_guard_web/app.py
```

Open:

```text
http://127.0.0.1:5000
```

For testing from a phone on the same Wi-Fi, use the laptop IPv4 address and port 5000. Camera access on a phone normally requires HTTPS; an HTTPS tunnel such as ngrok can be used for temporary testing.

## Run the Streamlit application

From the project root:

```powershell
streamlit run streamlit_app.py
```

The Streamlit version supports QR-image upload. The Flask version provides the browser camera interface.

## Important safety note

This is a research prototype. A LOW RISK result is not a guarantee that a website or payment recipient is trustworthy. Users should still verify the domain, sender, receiver name, and payment amount before continuing.

## Technologies

- Python
- Flask
- Streamlit
- OpenCV
- scikit-learn
- PyTorch
- Hugging Face Transformers
- DistilBERT / URLShield
- HTML, CSS, and JavaScript

