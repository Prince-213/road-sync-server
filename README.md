# Road Sync - Vehicle Document Confirmation Server

This is a FastAPI-based server for validating vehicle documents using OCR.

## Features
- POST routes for Insurance, Vehicle License, Roadworthiness Certificate, and Driver's License.
- OCR text extraction using `pytesseract`.
- Fuzzy name matching using `rapidfuzz`.
- Expiry date validation (must be > 2024).
- Returns checkup time and validation status.

## Requirements
To run this server, you need:
1. Python 3.7+
2. **Tesseract OCR Engine** installed on your system.
   - For Windows: Download the installer from UB Mannheim.
   - Add the Tesseract path to your system's Environment Variables.
3. Python packages listed in `requirements.txt`.

## Installation
The user indicated they will install the packages themselves, but for reference:
```bash
pip install -r requirements.txt
```

## Running the Server
```bash
python main.py
```
or
```bash
uvicorn main:app --reload
```

## API Usage
Endpoints:
- `POST /verify/insurance`
- `POST /verify/license`
- `POST /verify/roadworthiness`
- `POST /verify/drivers-license`

Parameters:
- `name`: String (The name of the person)
- `file`: Image File (Upload the document image)

Response Example:
```json
{
    "status": "validated",
    "message": "Validated",
    "document_type": "Insurance Certificate",
    "person_name": "John Doe",
    "checkup_time": "2026-04-01 20:20:00"
}
```
