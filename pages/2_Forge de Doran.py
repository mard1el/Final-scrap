import streamlit as st
import joblib
import pandas as pd

st.set_page_config(page_title="Estimateur de Prix LoL", page_icon="💰", layout="centered")

# --- 1. CHARGEMENT DU MODÈLE ---
@st.cache_resource
def load_model():
    # On charge le fichier généré par ton Random Forest
    try:
        return joblib.load("lol_price_model_rf.pkl")
    except FileNotFoundError:
        return None

data = load_model()

if data is None:
    st.error("❌ Fichier 'lol_price_model_rf.pkl' introuvable. Lance d'abord l'entraînement du modèle (train_price_model.py).")
    st.stop()

pipeline = data["pipeline"]
features_order = data["features"] # La liste exacte apprise par le modèle

# --- 2. INTERFACE ---
col1, col2 = st.columns([1, 5])

with col1:
    st.image("https://ddragon.leagueoflegends.com/cdn/16.1.1/img/profileicon/588.png", width=80)

with col2:
    st.title("Estimateur de Prix d'Objets")
    st.caption("Combien devrait coûter cet objet selon Riot Games ?")

# --- 3. DICTIONNAIRE DES ICÔNES ---
stat_icons = {
    "AD": "https://ddragon.leagueoflegends.com/cdn/16.1.1/img/item/1038.png",
    "AP": "https://ddragon.leagueoflegends.com/cdn/16.1.1/img/item/1026.png",
    "HP": "https://ddragon.leagueoflegends.com/cdn/16.1.1/img/item/1028.png",
    "Armor": "https://ddragon.leagueoflegends.com/cdn/16.1.1/img/item/1029.png",
    "MR": "https://ddragon.leagueoflegends.com/cdn/16.1.1/img/item/1057.png",
    "Mana": "https://ddragon.leagueoflegends.com/cdn/16.1.1/img/item/1027.png",
    "AttackSpeed": "https://ddragon.leagueoflegends.com/cdn/16.1.1/img/item/1042.png",
    "MoveSpeed": "https://ddragon.leagueoflegends.com/cdn/16.1.1/img/item/1001.png",
    "CritChance": "https://ddragon.leagueoflegends.com/cdn/16.1.1/img/item/3031.png",
    "AbilityHaste": "https://ddragon.leagueoflegends.com/cdn/16.1.1/img/item/6675.png",
    "Lethality": "https://ddragon.leagueoflegends.com/cdn/16.1.1/img/item/3134.png",
    "MagicPen": "https://ddragon.leagueoflegends.com/cdn/16.1.1/img/item/4645.png",     
    "FlatMagicPen": "https://ddragon.leagueoflegends.com/cdn/16.1.1/img/item/3020.png", 
    "Omnivamp": "https://ddragon.leagueoflegends.com/cdn/16.1.1/img/item/4633.png",
    "LifeSteal": "https://ddragon.leagueoflegends.com/cdn/16.1.1/img/item/1053.png"
}

# --- 4. FORMULAIRE DE SAISIE ---
user_inputs = {}
cols = st.columns(3)

for i, feature_name in enumerate(features_order):
    col = cols[i % 3]
    
    with col:
        # A. Affichage Icone + Titre
        sub_col1, sub_col2 = st.columns([1, 4])
        with sub_col1:
            img_url = stat_icons.get(feature_name)
            if img_url:
                st.image(img_url, width=35)
            else:
                st.write("❓") 
        
        with sub_col2:
            st.markdown(f"<div style='margin-top: 5px; font-weight: bold;'>{feature_name}</div>", unsafe_allow_html=True)

        # B. Logique intelligente pour le "Step" 
        # HP et Mana bougent par 50, Vitesse d'attaque par 0.01, le reste par 1 ou 5
        if feature_name in ["AttackSpeed"]:
            step_val = 0.01
            format_val = "%.2f"
        elif feature_name in ["HP", "Mana"]:
            step_val = 10.0
            format_val = "%.0f"
        elif feature_name in ["MagicPen", "FlatMagicPen", "Lethality", "Omnivamp", "LifeSteal", "CritChance", "MoveSpeed"]:
             step_val = 1.0 # Ces stats sont précises
             format_val = "%.0f"
        else:
            step_val = 5.0 # AD, AP, Armor, MR
            format_val = "%.0f"

        # C. Input
        val = st.number_input(
            label=feature_name,
            label_visibility="collapsed",
            value=0.0,
            step=step_val,
            format=format_val,
            key=feature_name
        )
        user_inputs[feature_name] = val
    
    if (i + 1) % 3 == 0:
        st.write("")

st.divider()

# --- 5. PRÉDICTION ---
if st.button("🔮 Estimer le Prix", use_container_width=True):
    
    # Création du DataFrame avec une seule ligne
    df_predict = pd.DataFrame([user_inputs])
    
    # SÉCURITÉ : On réordonne les colonnes exactement comme lors de l'entraînement
    
    try:
        df_predict = df_predict[features_order]
        
        # Prédiction
        prediction = pipeline.predict(df_predict)[0]
        
        # Affichage du résultat
        col_res1, col_res2 = st.columns([2, 1])
        
        with col_res1:
            st.success(f"### Prix Estimé : {int(prediction)} Gold")
            
        with col_res2:
            # Petits commentaires contextuels
            if prediction > 3500:
                st.write("🔥 **Tier :** Mythique / Ornn")
            elif prediction > 2600:
                st.write("⚔️ **Tier :** Légendaire")
            elif prediction > 1000:
                st.write("🔨 **Tier :** Composant Épique")
            elif prediction > 300:
                st.write("base **Tier :** Composant de base")
            else:
                st.write("🗑️ **Tier :** Consommable / Starter")
                
    except KeyError as e:
        st.error(f"Erreur de colonnes : Le modèle attend la stat {e} mais elle n'est pas dans le formulaire.")