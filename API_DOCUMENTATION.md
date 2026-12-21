# QR Guard API Documentation

## Base URL

When running locally:

```text
http://127.0.0.1:5000
```

## 1. Home page

### Request

```http
GET /
```

### Description

Returns the QR Guard web interface.

### Response

HTML page containing the camera scanner, image-upload control, and prediction panel.

## 2. Analyze QR content

### Request

```http
POST /api/analyze
Content-Type: application/json
```

### Request body

```json
{
  "content": "https://example.com"
}
```

### Field description

| Field | Type | Required | Description |
|---|---|---:|---|
| `content` | string | Yes | Text decoded from the QR code |

## Successful response

```json
{
  "status": "classified",
  "content": "https://example.com",
  "normalized_url": "https://example.com",
  "risk": "LOW RISK",
  "ml_score": 0.12,
  "dl_score": null,
  "dl_tokens": null,
  "dl_used": false,
  "decision_basis": "ML clear-low decision",
  "guidance": [
    "Check that the displayed destination is the website you expected.",
    "Avoid entering passwords or payment details if anything looks unusual.",
    "Proceed with caution; no automated scan can guarantee safety."
  ]
}
```

## Risk values

| Value | Meaning |
|---|---|
| `LOW RISK` | The model found no strong malicious indicators. |
| `HIGH RISK` | The URL contains strong malicious or phishing indicators. |
| `SUSPICIOUS` | The result needs manual verification. |
| `MANUAL REVIEW` | The content could not be processed normally. |
| `PAYMENT QR` | A UPI payment QR was detected. |

## UPI response

For a UPI QR code beginning with `upi://pay?`, the API returns payment guidance instead of treating it as a website:

```json
{
  "status": "upi",
  "content": "upi://pay?...",
  "risk": "PAYMENT QR",
  "guidance": [
    "Verify the recipient name and UPI ID in your payment app.",
    "Confirm the amount before approving payment.",
    "This scanner does not determine whether a payment recipient is trustworthy."
  ]
}
```

## Error responses

### Empty content

```http
HTTP 400 Bad Request
```

```json
{
  "status": "error",
  "message": "No QR content received."
}
```

### Content too long

```http
HTTP 400 Bad Request
```

```json
{
  "status": "error",
  "message": "QR content is too long."
}
```

## Example using PowerShell

```powershell
Invoke-RestMethod `
  -Uri "http://127.0.0.1:5000/api/analyze" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"content":"https://example.com"}'
```

## Security behavior

The API analyzes the decoded content but does not open, visit, or download the destination URL. Users should verify the domain and sender independently before proceeding.

