import os
import datetime
from bs4 import BeautifulSoup
from supabase import create_client, Client

# ==========================================
# 1. CONFIGURATION DE LA BASE DE DONNÉES
# ==========================================
SUPABASE_URL = "https://mrymjerimldvoxwihkgm.supabase.co"
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# ID du "Grand Marché de Lomé"
ID_MARCHE = "4527efc3-9858-4b2e-9681-d826e9799af7" 

# ==========================================
# 2. SOURCE DES DONNÉES (Simulation du Ministère)
# ==========================================
html_gouvernement = """
<html>
    <body>
        <h1>Communiqué Officiel - Plafonnement des prix</h1>
        <table id="prix-plafonds">
            <tr>
                <th>Produit</th>
                <th>Prix Max (FCFA)</th>
                <th>Unité</th>
            </tr>
            <tr>
                <td>Maïs (grain)</td>
                <td>800</td>
                <td>Bol (2.5kg)</td>
            </tr>
            <tr>
                <td>Riz importé brisure</td>
                <td>20000</td>
                <td>Sac (25kg)</td>
            </tr>
            <tr>
                <td>Huile végétale</td>
                <td>1200</td>
                <td>Litre</td>
            </tr>
        </table>
    </body>
</html>
"""

# ==========================================
# 3. EXTRACTION AVEC BEAUTIFULSOUP
# ==========================================
soup = BeautifulSoup(html_gouvernement, 'html.parser')
tableau_prix = soup.find('table', id='prix-plafonds')
lignes = tableau_prix.find_all('tr')[1:]

print("Début du traitement autonome...\n")

# ==========================================
# 4. GESTION INTELLIGENTE ET INSERTION
# ==========================================
for ligne in lignes:
    colonnes = ligne.find_all('td')
    
    produit_nom = colonnes[0].text
    prix_brut = colonnes[1].text
    unite = colonnes[2].text 
    
    prix_valeur = float(prix_brut.replace(" ", ""))
    
    # --- ÉTAPE A : VÉRIFICATION DU PRODUIT ---
    recherche = supabase.table("products").select("id").eq("name", produit_nom).execute()
    
    if len(recherche.data) > 0:
        id_produit = recherche.data[0]['id']
    else:
        nouveau_produit = supabase.table("products").insert({
            "name": produit_nom, 
            "unit": unite
        }).execute()
        id_produit = nouveau_produit.data[0]['id']
        print(f"✨ Nouveau produit : {produit_nom}")
        
    # --- ÉTAPE B : INSERTION DU PRIX ---
    donnees_prix = {
        "product_id": id_produit,
        "market_id": ID_MARCHE,
        "price": prix_valeur,
        "currency": "XOF",
        "date_recorded": datetime.date.today().isoformat(),
        "price_type": "plafond"
    }
    
    supabase.table("current_prices").upsert(
        donnees_prix, 
        on_conflict="product_id,market_id,price_type"
    ).execute()

print("Opération terminée avec succès !")