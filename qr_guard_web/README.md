# QR Guard web interface

Place this `qr_guard_web` folder inside the existing project root, beside:

- `QR_URL_Audit_Package/`
- `urlshield_distilbert/`

## Run on the development computer

Activate the existing virtual environment, then run:

```powershell
python qr_guard_web/app.py
```

Open `http://127.0.0.1:5000`.

## Mobile camera requirement

The page is responsive, but phone browsers require HTTPS for camera permission. For a phone test, use an HTTPS tunnel or deploy the Flask app behind HTTPS. Image upload remains available when live camera permission is unavailable.

## Privacy behavior

The browser decodes the QR image and sends only the decoded text to the local Flask backend. The backend never visits or opens the destination URL.
