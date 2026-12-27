from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, nullable=False)
    mot_de_passe_hash = Column(String, nullable=False)
    role = Column(String, nullable=False)          # admin / analyste / manager
    cree_le = Column(DateTime, default=datetime.utcnow)

class Customer(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True)

    nom = Column(String, nullable=False)
    email = Column(String)
    type_compte = Column(String)
    statut = Column(String, default="actif")
    cree_le = Column(DateTime, default=datetime.utcnow)
    comptes = relationship("Account", back_populates="client")
    transactions = relationship("Transaction", back_populates="client")

class Account(Base):
    __tablename__ = "accounts"
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    type = Column(String)
    solde = Column(Float, default=0.0)
    devise = Column(String, default="MAD")
    statut = Column(String, default="actif")

    client = relationship("Customer", back_populates="comptes")

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    account_id = Column(Integer, ForeignKey("accounts.id"))
    montant = Column(Float, nullable=False)
    type = Column(String)
    date_heure = Column(DateTime, default=datetime.utcnow)
    lieu = Column(String)
    marchand = Column(String)
    statut = Column(String, default="validee")
    client = relationship("Customer", back_populates="transactions")

class FraudPrediction(Base):

    __tablename__ = "fraud_predictions"
    id = Column(Integer, primary_key=True)
    transaction_id = Column(Integer, ForeignKey("transactions.id"))
    proba_fraude = Column(Float)
    score_risque = Column(Integer)
    niveau_risque = Column(String)                 # LOW / MEDIUM / HIGH / CRITICAL
    modele = Column(String)
    predit_le = Column(DateTime, default=datetime.utcnow)

class FraudAlert(Base):
    __tablename__ = "fraud_alerts"
    id = Column(Integer, primary_key=True)
    transaction_id = Column(Integer, ForeignKey("transactions.id"))
    niveau = Column(String)
    statut = Column(String, default="En attente")  # En attente / En investigation / Fraude confirmee / Faux positif
    notes = Column(Text)

    cree_le = Column(DateTime, default=datetime.utcnow)

class RiskProfile(Base):
    __tablename__ = "risk_profiles"
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    score_risque = Column(Integer)
    niveau = Column(String)
    maj_le = Column(DateTime, default=datetime.utcnow)

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String)
    details = Column(Text)

    date_heure = Column(DateTime, default=datetime.utcnow)