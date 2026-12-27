import random
from datetime import datetime, timedelta
from faker import Faker
from database import SessionLocal
import models

fake = Faker("fr_FR")
random.seed(42)
Faker.seed(42)

db = SessionLocal()

# Repartir propre (permet de relancer sans doublons)
db.query(models.Transaction).delete()
db.query(models.Account).delete()
db.query(models.Customer).delete()

db.commit()

# 1. Clients
clients = []
for _ in range(200):
    c = models.Customer(nom=fake.name(), email=fake.email(),
                        type_compte=random.choice(["Particulier", "Entreprise", "Premium"]))
    db.add(c)
    clients.append(c)
db.commit()

# 2. Comptes (1 a 2 par client)
for c in clients:
    for _ in range(random.randint(1, 2)):
        db.add(models.Account(customer_id=c.id,
                              type=random.choice(["Courant", "Epargne"]),

                              solde=round(random.uniform(500, 50000), 2)))
db.commit()

# 3. Transactions (~1,5% de fraudes injectees)
comptes = db.query(models.Account).all()
types = ["Achat", "Retrait", "Virement", "Paiement en ligne"]
marchands = ["Amazon", "Carrefour", "Shell", "Apple", "Booking", "Jumia", "Marjane", "PayPal"]
villes = ["Rabat", "Casablanca", "Marrakech", "Tanger", "Agadir", "Fes"]
n_fraudes = 0
for _ in range(5000):
    compte = random.choice(comptes)
    if random.random() < 0.015:                      # FRAUDE injectee
        montant = round(random.uniform(3000, 15000), 2)
        heure = random.choice([1, 2, 3, 4])
        ville = random.choice(["Dubai", "Londres", "Lagos", "Moscou"])
        statut = "fraude"

        n_fraudes += 1
    else:                                            # transaction NORMALE
        montant = round(random.uniform(10, 2000), 2)
        heure = random.randint(7, 22)
        ville = random.choice(villes)
        statut = "validee"
    dt = (datetime.now() - timedelta(days=random.randint(0, 90))).replace(
        hour=heure, minute=random.randint(0, 59))
    db.add(models.Transaction(customer_id=compte.customer_id, account_id=compte.id,
                              montant=montant, type=random.choice(types),
                              date_heure=dt, lieu=ville,
                              marchand=random.choice(marchands), statut=statut))
db.commit()

print(f"Donnees generees : {len(clients)} clients, {len(comptes)} comptes, 5000 transactions")
print(f"Dont {n_fraudes} fraudes injectees (statut = 'fraude')")

db.close()