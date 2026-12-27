import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

import joblib
import pandas as pd
from database import SessionLocal
import models

modele = joblib.load("models/fraud_model.pkl")
db = SessionLocal()

# Repartir propre
db.query(models.FraudAlert).delete()
db.query(models.FraudPrediction).delete()
db.commit()


# Charger et scorer toutes les transactions
txs = db.query(models.Transaction).all()
df = pd.DataFrame([{"montant": t.montant, "heure": t.date_heure.hour, "type": t.type,
                    "lieu": t.lieu, "marchand": t.marchand} for t in txs])
proba = modele.predict_proba(df[["montant", "heure", "type", "lieu", "marchand"]])[:, 1]

def niveau(s):
    if s >= 80: return "CRITICAL"
    if s >= 60: return "HIGH"
    if s >= 30: return "MEDIUM"
    return "LOW"

n_alertes = 0
for t, p in zip(txs, proba):
    s = round(float(p) * 100)
    niv = niveau(s)

    db.add(models.FraudPrediction(transaction_id=t.id, proba_fraude=float(p),
                                  score_risque=s, niveau_risque=niv, modele="XGBoost"))
    if s >= 60:                                   # HIGH / CRITICAL -> alerte
        db.add(models.FraudAlert(transaction_id=t.id, niveau=niv, statut="En attente"))
        n_alertes += 1
db.commit()
print(f"Predictions enregistrees : {len(txs)}")
print(f"Alertes creees (score >= 60) : {n_alertes}")
db.close()