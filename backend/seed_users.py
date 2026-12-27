from passlib.context import CryptContext
from database import SessionLocal
import models

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
db = SessionLocal()
db.query(models.User).delete()
db.commit()

comptes = [
    ("admin@smartbank.com",    "admin123",    "Admin"),
    ("analyste@smartbank.com", "analyste123", "Analyste fraude"),
    ("manager@smartbank.com",  "manager123",  "Banking Manager"),
]
for email, mdp, role in comptes:
    db.add(models.User(email=email, mot_de_passe_hash=pwd.hash(mdp), role=role))

db.commit()

print("Utilisateurs crees :")
for email, mdp, role in comptes:
    print(f"  {email} / {mdp}  ({role})")
db.close()