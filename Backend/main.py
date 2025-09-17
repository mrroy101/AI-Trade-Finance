from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
from fetch_process import process_document, summarize_contract
import shutil
import os
 
app = FastAPI()
 
UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"
 
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
 
@app.post("/process/")
async def process(form_data: str = Form(...), contract: UploadFile = File(...)):
    contract_path = os.path.join(UPLOAD_DIR, contract.filename)
    with open(contract_path, "wb") as buffer:
        shutil.copyfileobj(contract.file, buffer)
 
    payload_json = process_document(form_data, contract_path, OUTPUT_DIR)
 
    # Return the payload JSON instead of PDF file
    return JSONResponse(content=payload_json)
 
 
@app.post("/summarize/")
async def summarize_contract_endpoint(contract: UploadFile = File(...)):
    contract_path = os.path.join(UPLOAD_DIR, contract.filename)
    with open(contract_path, "wb") as buffer:
        shutil.copyfileobj(contract.file, buffer)
 
    summary_text = summarize_contract(contract_path)
 
    return JSONResponse(content={
        "filename": contract.filename,
        "summary": summary_text
    })