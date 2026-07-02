import os
from fastapi import FastAPI
from supabase import create_client, Client

# Tes identifiants Supabase
SUPABASE_URL = "https://mrymjerimldvoxwihkgm.supabase.co"

# ⚠️ REMPLACE LA VALEUR CI-DESSOUS PAR TA CLÉ COMPLÈTE (celle qui commence par sb_publishable...)
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Initialisation de la connexion à la base de données
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

app = FastAPI(title="PriceMap API", description="API du MVP PriceMap")

@app.get("/")
def home():
    return {"message": "Bienvenue sur le moteur de PriceMap !"}

@app.get("/ping")
def ping_server():
    return {"status": "Serveur actif", "phase": "MVP Phase 1"}

@app.get("/marches")
def get_marches():
    """Récupère la liste de tous les marchés depuis Supabase"""
    # On interroge la table 'markets' de ta base PostgreSQL
    response = supabase.table("markets").select("*").execute()
    return response.data

@app.get("/prix")
def get_latest_prices():
    # On va chercher les prix dans la table 'current_prices'
    # On fait une jointure pour récupérer aussi le nom du produit associé
    response = supabase.table("current_prices").select("price, date_recorded, products(name, unit)").execute()
    return response.data