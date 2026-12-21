# Malicious QR Code Detection using ML/DL

## 1. Abstract

QR codes are widely used for websites, payments, tickets, and information sharing. However, attackers can replace a genuine QR code with one that redirects users to phishing pages or unsafe destinations. This project develops QR Guard, a system that decodes QR content and checks the destination before the user opens it.

The project combines a machine-learning URL classifier with a deep-learning URL model. The ML model performs the first classification. When the ML result is uncertain, the deep-learning model provides an additional decision. The system displays a clear risk label and safety guidance to the user.

## 2. Problem statement

Users often open QR-code destinations without knowing whether the destination is genuine. Existing QR scanners usually decode and open the content but do not explain the security risk. A system is therefore required to inspect QR content before opening it and warn users about potentially malicious destinations.

## 3. Objectives

- Decode QR codes from a camera or uploaded image.
- Extract and normalize the QR destination.
- Classify website URLs as low risk, high risk, or requiring review.
- Use an ML model for fast URL classification.
- Use a DL model when the ML result is uncertain.
- Provide simple safety instructions to the user.
- Avoid opening or visiting the scanned destination automatically.

## 4. Proposed system

The user scans a QR code or uploads a QR image. The QR content is decoded, normalized, and passed to the URL-analysis pipeline. The ML model produces a probability score. Clear scores are classified directly. Uncertain scores are passed to the DL model. The final result and guidance are then displayed in the web interface.

## 5. System workflow

```text
QR image/camera
      ↓
QR code decoding
      ↓
Content validation
      ↓
URL normalization
      ↓
ML URL classification
      ↓
Is the result uncertain?
   ┌──┴──┐
  No    Yes
  ↓      ↓
Final   DL URL classification
result       ↓
        Final result
              ↓
     Risk label and guidance
```

## 6. Machine-learning model

The ML component uses character-level URL features. Character-level features are useful because malicious URLs often contain suspicious words, unusual symbols, long paths, misleading subdomains, or obfuscated text.

The model returns a probability score between 0 and 1. The application uses threshold-based decisions:

- Score below 0.35: LOW RISK
- Score from 0.35 to below 0.65: uncertain; use the DL model
- Score 0.65 or above: HIGH RISK

## 7. Deep-learning model

The DL component uses a URLShield DistilBERT model. The tokenizer converts the URL into tokens and the model produces class probabilities. The DL model is used only for uncertain ML results, which reduces unnecessary computation.

## 8. Special QR handling

- UPI QR codes are identified separately. The user is asked to verify the receiver name, UPI ID, and payment amount.
- Official GitHub URLs are handled as a known-domain case.
- Empty or unsupported QR content is sent for manual review.
- The application does not automatically open the decoded URL.

## 9. Technologies used

| Layer | Technology |
|---|---|
| Language | Python |
| Backend | Flask |
| Alternative interface | Streamlit |
| QR decoding | OpenCV |
| ML | scikit-learn, joblib |
| DL | PyTorch, Hugging Face Transformers |
| Frontend | HTML, CSS, JavaScript |
| Model | Character-level URL model and URLShield DistilBERT |

## 10. Advantages

- Checks the QR destination before opening it.
- Combines fast ML classification with DL verification.
- Gives understandable risk labels.
- Provides guidance instead of only showing a probability.
- Supports image upload and browser-based scanning.
- Keeps the destination unopened during analysis.

## 11. Limitations

- A prediction cannot guarantee that a website is safe.
- Camera access on mobile browsers requires HTTPS.
- Large DL models need more memory and startup time.
- New or highly obfuscated attacks may require additional training data.
- UPI analysis verifies the displayed payment information but cannot prove that the recipient is trustworthy.

## 12. Future scope

- Add a larger and regularly updated malicious-URL dataset.
- Add domain reputation and threat-intelligence APIs.
- Add browser and mobile-app integration.
- Improve explainability by showing the URL features that caused a warning.
- Optimize the DL model for low-memory deployment.
- Add user feedback for continuous model improvement.

## 13. Conclusion

QR Guard provides a safer way to use QR codes by analyzing their content before opening the destination. The combined ML and DL approach supports fast classification while allowing deeper analysis of uncertain URLs. The system is suitable as a research prototype and can be extended with larger datasets, reputation services, and optimized deployment.

