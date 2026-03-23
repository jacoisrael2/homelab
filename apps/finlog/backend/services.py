import pandas as pd
from ofxparse import OfxParser
from sqlalchemy.orm import Session
from . import models, schemas
import io
from openai import OpenAI
import os
import json

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

async def process_file(file, db: Session):
    filename = file.filename
    content = await file.read()
    
    if filename.endswith('.ofx'):
        return process_ofx(content, db)
    elif filename.endswith('.csv'):
        return process_csv(content, db)
    elif filename.endswith(('.xls', '.xlsx')):
        return process_excel(content, db)
    else:
        return {"error": "Formato de arquivo não suportado"}

def process_ofx(content, db: Session):
    ofx = OfxParser.parse(io.BytesIO(content))
    account = ofx.account
    statement = account.statement
    transactions = []
    
    for tx in statement.transactions:
        new_tx = models.Transaction(
            date=tx.date,
            description=tx.memo,
            amount=float(tx.amount),
            type=models.TransactionType.EXPENSE if tx.amount < 0 else models.TransactionType.INCOME,
            raw_data=str(tx.id)
        )
        db.add(new_tx)
        transactions.append(new_tx)
    
    db.commit()
    return {"message": f"{len(transactions)} transações importadas de OFX"}

def process_csv(content, db: Session):
    df = pd.read_csv(io.BytesIO(content))
    # Assume colunas: data, descricao, valor
    for _, row in df.iterrows():
        new_tx = models.Transaction(
            date=pd.to_datetime(row['data']),
            description=row['descricao'],
            amount=float(row['valor']),
            type=models.TransactionType.EXPENSE if row['valor'] < 0 else models.TransactionType.INCOME
        )
        db.add(new_tx)
    db.commit()
    return {"message": "CSV importado com sucesso"}

def process_excel(content, db: Session):
    df = pd.read_excel(io.BytesIO(content))
    for _, row in df.iterrows():
        new_tx = models.Transaction(
            date=pd.to_datetime(row['data']),
            description=row['descricao'],
            amount=float(row['valor']),
            type=models.TransactionType.EXPENSE if row['valor'] < 0 else models.TransactionType.INCOME
        )
        db.add(new_tx)
    db.commit()
    return {"message": "Excel importado com sucesso"}

def classify_with_ai(db: Session):
    # Buscar transações não classificadas
    unclassified = db.query(models.Transaction).filter(models.Transaction.category_id == None).all()
    if not unclassified:
        return {"message": "Nenhuma transação para classificar"}

    # Buscar categorias existentes
    categories = db.query(models.Category).all()
    cat_list = [c.name for c in categories]
    
    for tx in unclassified:
        prompt = f"""
        Classifique a seguinte transação financeira em uma das categorias: {cat_list}
        Descrição: {tx.description}
        Valor: {tx.amount}
        Responda apenas o nome da categoria em formato JSON: {{"category": "nome"}}
        """
        
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={ "type": "json_object" }
        )
        
        result = json.loads(response.choices[0].message.content)
        cat_name = result.get("category")
        
        # Atribuir categoria (ou criar se não existir)
        category = db.query(models.Category).filter(models.Category.name == cat_name).first()
        if not category:
            category = models.Category(name=cat_name)
            db.add(category)
            db.commit()
            db.refresh(category)
            
        tx.category_id = category.id
        tx.is_ai_classified = True
        db.add(tx)
    
    db.commit()
    return {"message": f"{len(unclassified)} transações classificadas por IA"}

def get_dashboard_stats(db: Session):
    # Implementação básica de estatísticas
    total_income = db.query(models.Transaction).filter(models.Transaction.type == models.TransactionType.INCOME).sum(models.Transaction.amount) or 0
    total_expense = db.query(models.Transaction).filter(models.Transaction.type == models.TransactionType.EXPENSE).sum(models.Transaction.amount) or 0
    
    return {
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": total_income + total_expense
    }
