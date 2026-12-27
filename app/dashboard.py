# =====================================================================
#  SmartBank AI - Frontend Streamlit (auth + roles + alertes + API)
# =====================================================================

import requests
import pandas as pd
import streamlit as st
import plotly.express as px

API = "http://localhost:8000"

st.set_page_config(page_title="SmartBank AI", page_icon="🏦", layout="wide",
                   initial_sidebar_state="expanded")

NAVY, CYAN = "#0F172A", "#06B6D4"
GRAD_CYAN = "linear-gradient(135deg,#06B6D4,#0891B2)"
GRAD_NAVY = "linear-gradient(135deg,#1E293B,#0F172A)"
GRAD_RED = "linear-gradient(135deg,#EF4444,#B91C1C)"
GRAD_GREEN = "linear-gradient(135deg,#10B981,#059669)"


def api_get(path, **params):
    try:
        return requests.get(f"{API}{path}", params=params, timeout=10).json()
    except Exception:
        return None


def api_post(path, payload):
    try:
        return requests.post(f"{API}{path}", json=payload, timeout=10).json()
    except Exception:
        return None


def api_patch(path, payload):
    try:
        return requests.patch(f"{API}{path}", json=payload, timeout=10).json()
    except Exception:
        return None


def fr(x):
    return f"{float(x):,.0f}".replace(",", " ")


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family:'Inter', sans-serif; }
#MainMenu, footer { visibility:hidden; }
.block-container { padding-top:1.4rem; }
.topbar { display:flex; align-items:center; gap:12px; padding:2px 0 14px;
          border-bottom:1px solid #E7EAF0; margin-bottom:14px; }
.tb-logo { font-size:30px; }
.tb-title { font-size:26px; font-weight:800; color:#0F172A; }
.tb-sub { font-size:15px; color:#64748B; font-weight:500; }
.kpi { background:#fff; border:1px solid #E7EAF0; border-radius:16px; padding:16px 18px;
       display:flex; align-items:center; gap:14px; box-shadow:0 4px 14px rgba(15,23,42,.05); }
.kpi-ic { width:50px; height:50px; border-radius:13px; display:flex; align-items:center;
          justify-content:center; font-size:24px; flex:0 0 auto; }
.kpi-l { font-size:13px; color:#64748B; font-weight:600; }
.kpi-v { font-size:22px; font-weight:800; color:#0F172A; line-height:1.1; margin-top:2px; }
.sec { font-size:18px; font-weight:700; color:#0F172A; margin:12px 0 8px; }
.sb-card { background:linear-gradient(135deg,#0F172A,#0891B2); border-radius:14px;
           padding:16px; color:#fff; margin-bottom:12px; }
.sb-card .b { font-size:20px; font-weight:800; }
.sb-card .s { font-size:12.5px; opacity:.92; margin-top:2px; }
.login-head { text-align:center; margin:7vh 0 18px; }
.login-head .lg { font-size:50px; }
.login-head h1 { font-size:32px; font-weight:800; color:#0891B2; margin:6px 0 2px; }
.login-head p { color:#64748B; }
</style>
""", unsafe_allow_html=True)


def kpi(col, ic, lab, val, grad):
    col.markdown(
        f"<div class='kpi'><div class='kpi-ic' style='background:{grad}'>{ic}</div>"
        f"<div><div class='kpi-l'>{lab}</div><div class='kpi-v'>{val}</div></div></div>",
        unsafe_allow_html=True)


# ---------- Authentification ----------
if "auth" not in st.session_state:
    st.session_state.auth = None

if st.session_state.auth is None:
    _, c, _ = st.columns([1, 1.3, 1])
    with c:
        st.markdown("<div class='login-head'><div class='lg'>🏦</div>"
                    "<h1>SmartBank AI</h1><p>Plateforme de détection de fraude</p></div>",
                    unsafe_allow_html=True)
        email = st.text_input("Email")
        mdp = st.text_input("Mot de passe", type="password")
        if st.button("Se connecter", type="primary", use_container_width=True):
            res = api_post("/login", {"email": email, "mot_de_passe": mdp})
            if res is None:
                st.error("⚠️ API non disponible. Lance : uvicorn main:app --app-dir backend --reload")
            elif res.get("ok"):
                st.session_state.auth = {"email": res["email"], "role": res["role"]}
                st.rerun()
            else:
                st.error("Identifiants incorrects.")
        st.caption("Démo : admin@smartbank.com / admin123")
    st.stop()

role = st.session_state.auth["role"]

# ---------- RBAC : pages autorisees par role ----------
PAGES = {
    "Admin": ["📊 Dashboard", "💳 Transactions", "🚨 Alertes", "🔎 Analyser une transaction"],
    "Analyste fraude": ["📊 Dashboard", "💳 Transactions", "🚨 Alertes", "🔎 Analyser une transaction"],
    "Banking Manager": ["📊 Dashboard", "💳 Transactions", "🚨 Alertes"],
}
pages_dispo = PAGES.get(role, ["📊 Dashboard"])

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("<div class='sb-card'><div class='b'>🏦 SmartBank AI</div>"
                "<div class='s'>Plateforme de détection de fraude</div></div>",
                unsafe_allow_html=True)
    st.markdown(f"**Connecté :** {st.session_state.auth['email']}")
    st.caption(f"Rôle : {role}")
    if st.button("Se déconnecter", use_container_width=True):
        st.session_state.auth = None
        st.rerun()
    st.divider()
    page = st.radio("Navigation", pages_dispo)

# ---------- Verifier l'API ----------
stats = api_get("/stats")
if stats is None:
    st.error("⚠️ API non disponible. Lance : uvicorn main:app --app-dir backend --reload --port 8000")
    st.stop()

# ---------- En-tete ----------
st.markdown("<div class='topbar'><span class='tb-logo'>🏦</span>"
            "<span class='tb-title'>SmartBank AI</span>"
            "<span class='tb-sub'>Plateforme bancaire intelligente</span></div>",
            unsafe_allow_html=True)

# ---------- Page : Dashboard ----------
if page == "📊 Dashboard":
    c1, c2, c3, c4 = st.columns(4)
    kpi(c1, "💳", "Transactions", fr(stats["total_transactions"]), GRAD_CYAN)
    kpi(c2, "🚨", "Fraudes", fr(stats["fraudes"]), GRAD_RED)
    kpi(c3, "📉", "Taux de fraude", f"{stats['taux_fraude']} %", GRAD_NAVY)
    kpi(c4, "💰", "Montant total", f"{fr(stats['montant_total'])} MAD", GRAD_GREEN)

    g, d = st.columns([1, 1])
    with g:
        st.markdown("<div class='sec'>Fraudes vs transactions normales</div>", unsafe_allow_html=True)
        rep = pd.DataFrame({"Type": ["Normales", "Fraudes"],
                            "Nombre": [stats["total_transactions"] - stats["fraudes"], stats["fraudes"]]})
        fig = px.pie(rep, names="Type", values="Nombre", hole=0.55,
                     color_discrete_sequence=[CYAN, "#EF4444"])
        fig.update_layout(height=320, margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig, use_container_width=True)
    with d:
        st.markdown("<div class='sec'>Transactions récentes</div>", unsafe_allow_html=True)
        tx = api_get("/transactions", limit=12)
        if tx:
            df = pd.DataFrame(tx)[["id", "montant", "type", "lieu", "marchand", "statut"]]
            st.dataframe(df, use_container_width=True, hide_index=True, height=320)

# ---------- Page : Transactions ----------
elif page == "💳 Transactions":
    st.markdown("<div class='sec'>Transactions (100 dernières)</div>", unsafe_allow_html=True)
    tx = api_get("/transactions", limit=100)
    if tx:
        df = pd.DataFrame(tx)
        choix = st.selectbox("Filtrer par statut", ["Toutes", "fraude", "validee"])
        if choix != "Toutes":
            df = df[df["statut"] == choix]
        st.dataframe(df[["id", "client_id", "montant", "type", "date_heure", "lieu", "marchand", "statut"]],
                     use_container_width=True, hide_index=True, height=520)

# ---------- Page : Alertes ----------
elif page == "🚨 Alertes":
    alertes = api_get("/alerts")
    if not alertes:
        st.info("Aucune alerte pour le moment.")
    else:
        df = pd.DataFrame(alertes)
        c1, c2, c3 = st.columns(3)
        kpi(c1, "🚨", "Alertes totales", str(len(df)), GRAD_RED)
        kpi(c2, "🔴", "Critiques", str(int((df["niveau"] == "CRITICAL").sum())), GRAD_NAVY)
        kpi(c3, "⏳", "En attente", str(int((df["statut"] == "En attente").sum())), GRAD_CYAN)

        st.markdown("<div class='sec'>Liste des alertes</div>", unsafe_allow_html=True)
        st.dataframe(df[["id", "transaction_id", "niveau", "montant", "lieu", "marchand", "statut"]],
                     use_container_width=True, hide_index=True, height=360)

        if role in ("Admin", "Analyste fraude"):
            st.markdown("<div class='sec'>Traiter une alerte</div>", unsafe_allow_html=True)
            cc1, cc2, cc3 = st.columns([1, 2, 1])
            aid = cc1.number_input("ID de l'alerte", min_value=1, step=1)
            nouv = cc2.selectbox("Nouveau statut",
                                 ["En attente", "En investigation", "Fraude confirmee", "Faux positif"])
            if cc3.button("Mettre à jour", type="primary"):
                r = api_patch(f"/alerts/{int(aid)}", {"statut": nouv})
                if r and r.get("ok"):
                    st.success(f"Alerte {int(aid)} mise à jour → {nouv}")
                    st.rerun()
                else:
                    st.error("Alerte introuvable.")
        else:
            st.caption("👁️ Consultation seule — seuls Admin et Analyste peuvent traiter les alertes.")

# ---------- Page : Analyser une transaction ----------
elif page == "🔎 Analyser une transaction":
    st.markdown("<div class='sec'>🔎 Analyser une transaction en direct</div>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    montant = c1.number_input("Montant (MAD)", min_value=0.0, value=5000.0, step=100.0)
    heure = c2.slider("Heure de la transaction", 0, 23, 3)
    typ = c1.selectbox("Type", ["Achat", "Retrait", "Virement", "Paiement en ligne"])
    lieu = c2.selectbox("Lieu", ["Rabat", "Casablanca", "Marrakech", "Tanger",
                                 "Dubai", "Londres", "Lagos", "Moscou"])
    marchand = c1.selectbox("Marchand", ["Amazon", "Carrefour", "Shell", "Apple",
                                         "Booking", "Jumia", "Marjane", "PayPal"])
    if st.button("Analyser", type="primary"):
        res = api_post("/score", {"montant": montant, "heure": heure, "type": typ,
                                  "lieu": lieu, "marchand": marchand})
        if res:
            cc1, cc2 = st.columns([1, 2])
            cc1.metric("Score de risque", f"{res['score_risque']} / 100")
            niveau = res["niveau_risque"]
            with cc2:
                if niveau in ("HIGH", "CRITICAL"):
                    st.error(f"🚨 Niveau de risque : **{niveau}**")
                elif niveau == "MEDIUM":
                    st.warning(f"⚠️ Niveau de risque : **{niveau}**")
                else:
                    st.success(f"✅ Niveau de risque : **{niveau}**")
        else:
            st.error("Erreur lors de l'appel à l'API.")