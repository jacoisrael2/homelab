from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import os
from dotenv import load_dotenv

from . import models, schemas, database, services

load_dotenv()

app = FastAPI(title="Finanças Pessoais IA", version="1.0.0")

# Dependency
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"message": "Bem-vindo à API de Finanças Pessoais com IA"}

@app.post("/upload", tags=["Transactions"])
async def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    # Logic for OFX, CSV, Excel processing will be here
    return await services.process_file(file, db)

@app.get("/transactions", response_model=List[schemas.Transaction], tags=["Transactions"])
def get_transactions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.Transaction).offset(skip).limit(limit).all()

@app.get("/dashboard", tags=["Analytics"])
def get_dashboard_data(db: Session = Depends(get_db)):
    # Logic for dashboard stats
    return services.get_dashboard_stats(db)

@app.post("/classify-ai", tags=["AI"])
def classify_transactions_ai(db: Session = Depends(get_db)):
    # Logic for AI classification
    return services.classify_with_ai(db)
