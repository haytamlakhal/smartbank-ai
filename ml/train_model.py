import os
import pandas as pd
import joblib
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score
from xgboost import XGBClassifier

load_dotenv()
url = (f"postgresql+psycopg2://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}"
       f"@{os.getenv('POSTGRES_HOST')}:{os.getenv('POSTGRES_PORT')}/{os.getenv('POSTGRES_DB')}")
engine = create_engine(url)


# 1. Charger les transactions depuis la base
df = pd.read_sql("SELECT montant, date_heure, type, lieu, marchand, statut FROM transactions", engine)

# 2. Feature engineering
df["heure"] = pd.to_datetime(df["date_heure"]).dt.hour
df["fraude"] = (df["statut"] == "fraude").astype(int)

num = ["montant", "heure"]
cat = ["type", "lieu", "marchand"]
X, y = df[num + cat], df["fraude"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

# 3. Pipeline : encodage des categories + XGBoost

pre = ColumnTransformer(
    [("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat)],
    remainder="passthrough")
ratio = (y_train == 0).sum() / max((y_train == 1).sum(), 1)   # gere le desequilibre
pipe = Pipeline([
    ("pre", pre),
    ("xgb", XGBClassifier(n_estimators=200, max_depth=4, learning_rate=0.1,
                          scale_pos_weight=ratio, eval_metric="logloss", random_state=42)),
])
pipe.fit(X_train, y_train)

# 4. Evaluation
proba = pipe.predict_proba(X_test)[:, 1]
pred = pipe.predict(X_test)
print(classification_report(y_test, pred, target_names=["Normal", "Fraude"], digits=3))
print("ROC-AUC :", round(roc_auc_score(y_test, proba), 3))


# 5. Sauvegarder le pipeline complet (encodage + modele)
os.makedirs("models", exist_ok=True)
joblib.dump(pipe, "models/fraud_model.pkl")
print("Modele sauvegarde dans models/fraud_model.pkl")