# QR Guard User Guide

## What QR Guard does

QR Guard checks the content of a QR code before the user opens it. It displays a risk label and explains what the user should do next.

## Start the application

Open PowerShell in the project folder and run:

```powershell
python qr_guard_web/app.py
```

Open the address shown in the terminal, normally:

```text
http://127.0.0.1:5000
```

## Scan a QR code with the camera

1. Open QR Guard in a supported browser.
2. Allow camera permission when requested.
3. Place the complete QR code inside the camera frame.
4. Keep the QR code steady and well-lit.
5. Wait for the prediction to appear.

For mobile camera access, the website must use HTTPS. A temporary HTTPS tunnel can be used for testing.

## Open the website on a mobile phone

### Option 1: Open over the same Wi-Fi

1. Connect the laptop and phone to the same Wi-Fi network.
2. Start Flask on the laptop:

```powershell
python qr_guard_web/app.py
```

3. Run `ipconfig` on the laptop and find the Wi-Fi IPv4 address, for example `192.168.31.142`.
4. Open this address on the phone:

```text
http://192.168.31.142:5000
```

5. If the page does not open, allow Python through Windows Firewall for Private networks.

### Option 2: Use HTTPS for mobile camera access

Mobile browsers usually block camera access on an ordinary HTTP address. To create a temporary HTTPS address:

1. Keep Flask running on port 5000.
2. Open a second PowerShell window.
3. Run:

```powershell
ngrok http 5000
```

4. Copy the generated `https://...ngrok-free.app` address.
5. Open that HTTPS address on the phone.
6. Allow camera permission when the browser asks.

Both the Flask terminal and ngrok terminal must remain open while the phone is using the website.

## Upload a QR image

1. Select **Upload image**.
2. Choose a PNG, JPG, JPEG, or WEBP image.
3. Make sure the QR code is clear and not cropped.
4. Wait for QR Guard to decode and analyze the content.

## Understand the result

### LOW RISK

The model did not find strong malicious indicators. Still check that the domain is the one you expected before entering information.

### HIGH RISK

The URL contains indicators commonly associated with phishing or unsafe destinations. Do not open the destination or enter personal, password, or payment information.

### SUSPICIOUS / MANUAL REVIEW

The result is uncertain or the content could not be processed normally. Do not open it until the domain and sender have been verified independently.

### PAYMENT QR

The QR code contains a UPI payment address. Verify the receiver name, UPI ID, and amount inside the payment application before approving the transaction.

## If the QR code is not detected

- Use a sharper image.
- Improve the lighting.
- Keep the complete QR code visible.
- Avoid glare and motion blur.
- Try uploading the original QR image instead of a screenshot.

## Privacy and safety

QR Guard does not automatically open the scanned destination. The decoded content is analyzed to produce a result. A LOW RISK result is not a guarantee of safety, so always verify the domain, sender, receiver, and payment amount.

