# main.py

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from datetime import datetime
from utils.ocr import validate_document_data
import uvicorn

app = FastAPI(title="Road Sync - Vehicle Document Confirmation Server")

async def process_verification(file: UploadFile, person_name: str, doc_type: str, verify_name: bool = True):
    """Common logic for document verification."""
    contents = await file.read()
    
    # Run validation logic
    is_validated, message = validate_document_data(contents, person_name, verify_name=verify_name)
    
    status = "validated" if is_validated else "not validated"
    
    return {
        "status": status,
        "message": message,
        "document_type": doc_type,
        "person_name": person_name,
        "checkup_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

@app.post("/verify/insurance")
async def verify_insurance(
    name: str = Form(...),
    file: UploadFile = File(...)
):
    """Verify Insurance Certificate."""
    return await process_verification(file, name, "Insurance Certificate", verify_name=True)

@app.post("/verify/license")
async def verify_license(
    name: str = Form(...),
    file: UploadFile = File(...)
):
    """Verify Vehicle License."""
    return await process_verification(file, name, "Vehicle License", verify_name=False)

@app.post("/verify/roadworthiness")
async def verify_roadworthiness(
    name: str = Form(...),
    file: UploadFile = File(...)
):
    """Verify Roadworthiness Certificate."""
    return await process_verification(file, name, "Roadworthiness Certificate", verify_name=False)

@app.post("/verify/drivers-license")
async def verify_drivers_license(
    name: str = Form(...),
    file: UploadFile = File(...)
):
    """Verify Driver's License."""
    print(name)
    return await process_verification(file, name, "Driver's License", verify_name=True)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
