from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import datetime
import enum

Base = declarative_base()

class TransactionType(enum.Enum):
    INCOME = "income"
    EXPENSE = "expense"
    INVESTMENT = "investment"

class Category(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    description = Column(String, nullable=True)
    transactions = relationship("Transaction", back_populates="category")

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, default=datetime.datetime.utcnow)
    description = Column(String)
    amount = Column(Float)
    type = Column(Enum(TransactionType))
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    is_ai_classified = Column(Boolean, default=False)
    raw_data = Column(String, nullable=True) # Original data from file
    
    category = relationship("Category", back_populates="transactions")

class Investment(Base):
    __tablename__ = "investments"
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, index=True) # e.g., PETR4, AAPL
    quantity = Column(Float)
    average_price = Column(Float)
    current_price = Column(Float, nullable=True)
    type = Column(String) # e.g., Stock, REIT, Crypto
    location = Column(String) # BR or Exterior
