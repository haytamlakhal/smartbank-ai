import joblib
import pandas as pd
from fastapi import FastAPI, Depends
from pydantic import BaseModel
from passlib.context import CryptContext
from sqlalchemy import func
from sqlalchemy.orm import Session
from database import SessionLocal
import models

app = FastAPI(title="SmartBank AI API",
              description="API de la plateforme de detection de fraude")

modele = joblib.load("models/fraud_model.pkl")
pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def niveau_risque(score):
    if score >= 80: return "CRITICAL"
    if score >= 60: return "HIGH"
    if score >= 30: return "MEDIUM"
    return "LOW"

class TransactionIn(BaseModel):
    montant: float
    heure: int

    type: str
    lieu: str
    marchand: str

class LoginIn(BaseModel):
    email: str
    mot_de_passe: str

@app.get("/")
def accueil():
    return {"message": "SmartBank AI API operationnelle"}

@app.post("/login")
def login(creds: LoginIn, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == creds.email).first()
    if user and pwd_ctx.verify(creds.mot_de_passe, user.mot_de_passe_hash):

        return {"ok": True, "email": user.email, "role": user.role}
    return {"ok": False}

@app.get("/stats")
def stats(db: Session = Depends(get_db)):
    total = db.query(models.Transaction).count()
    fraudes = db.query(models.Transaction).filter(models.Transaction.statut == "fraude").count()
    montant = db.query(func.sum(models.Transaction.montant)).scalar() or 0
    return {"total_transactions": total, "fraudes": fraudes,
            "taux_fraude": round(fraudes / total * 100, 3) if total else 0,
            "montant_total": round(float(montant), 2),
            "nb_clients": db.query(models.Customer).count()}

@app.get("/transactions")
def transactions(limit: int = 50, db: Session = Depends(get_db)):
    rows = (db.query(models.Transaction)

              .order_by(models.Transaction.date_heure.desc()).limit(limit).all())
    return [{"id": t.id, "client_id": t.customer_id, "montant": t.montant,
             "type": t.type, "date_heure": t.date_heure, "lieu": t.lieu,
             "marchand": t.marchand, "statut": t.statut} for t in rows]

@app.get("/customers")
def customers(limit: int = 50, db: Session = Depends(get_db)):
    rows = db.query(models.Customer).limit(limit).all()
    return [{"id": c.id, "nom": c.nom, "email": c.email,
             "type_compte": c.type_compte, "statut": c.statut} for c in rows]

@app.post("/score")
def score(tx: TransactionIn):
    X = pd.DataFrame([tx.model_dump()])
    proba = float(modele.predict_proba(X)[0, 1])
    s = round(proba * 100)

    return {"proba_fraude": round(proba, 4), "score_risque": s,
            "niveau_risque": niveau_risque(s)}
# --- Alertes de fraude ---
class StatutIn(BaseModel):
    statut: str

@app.get("/alerts")
def alerts(db: Session = Depends(get_db)):
    rows = db.query(models.FraudAlert).order_by(models.FraudAlert.id.desc()).all()
    out = []
    for a in rows:
        t = db.get(models.Transaction, a.transaction_id)
        out.append({"id": a.id, "transaction_id": a.transaction_id,
                    "niveau": a.niveau, "statut": a.statut,
                    "montant": t.montant if t else None,
                    "lieu": t.lieu if t else None,
                    "marchand": t.marchand if t else None})
    return out

@app.patch("/alerts/{alert_id}")
def maj_alerte(alert_id: int, data: StatutIn, db: Session = Depends(get_db)):
    a = db.get(models.FraudAlert, alert_id)
    if not a:
        return {"ok": False}
    a.statut = data.statut
    db.commit()
    return {"ok": True, "statut": a.statut}