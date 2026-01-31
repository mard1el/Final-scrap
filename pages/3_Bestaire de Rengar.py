import streamlit as st
import pandas as pd
import os
import plotly.graph_objects as go

st.set_page_config(page_title="Champions LoL", page_icon="🏆", layout="wide")

# --- 1. CHARGEMENT DES DONNÉES ---
file_path = "présentation_champions_complets.csv"

if not os.path.exists(file_path):
    st.error(f"❌ Le fichier '{file_path}' est introuvable.")
    st.stop()

# Lecture du fichier avec le séparateur ";"
df = pd.read_csv(file_path, sep=";")

# --- 2. INTERFACE PRINCIPALE ---
st.title("🧙‍♂️ Encyclopédie des Champions")
st.markdown("Explorez les statistiques, les compétences et l'histoire des champions.")

# Filtres
col_filter1, col_filter2 = st.columns(2)
with col_filter1:
    classes_dispo = ["Tous"] + sorted(list(df["Class"].dropna().unique()))
    choix_classe = st.selectbox("Filtrer par Classe :", classes_dispo)

with col_filter2:
    search_term = st.text_input("Rechercher un champion :", "")

# Application des filtres
df_filtered = df.copy()
if choix_classe != "Tous":
    df_filtered = df_filtered[df_filtered["Class"] == choix_classe]

if search_term:
    df_filtered = df_filtered[df_filtered["Name"].str.contains(search_term, case=False, na=False)]

# --- 3. LES ONGLETS ---
tab1, tab2 = st.tabs(["📊 Tableau Comparatif", "📜 Fiche Détaillée"])

# === ONGLET 1 : TABLEAU ===
with tab1:
    st.caption(f"{len(df_filtered)} champions trouvés.")
    
    # Sélection des colonnes à afficher 
    cols_to_show = ["Name", "Title", "Class", "ImageURL", "HP", "MoveSpeed", "AttackRange", "AD", "Armor", "MR"]
    
    st.dataframe(
        df_filtered[cols_to_show],
        use_container_width=True,
        hide_index=True,
        column_config={
            "ImageURL": st.column_config.ImageColumn("Aperçu", width="small"),
            "HP": st.column_config.ProgressColumn("PV Base", min_value=300, max_value=700, format="%d"),
            "MoveSpeed": st.column_config.NumberColumn("Vitesse", format="%d"),
            "AD": st.column_config.NumberColumn("Attaque", format="%d"), # Changé AttackDamage -> AD
            "MR": st.column_config.NumberColumn("Res. Magique", format="%d"), # Changé Spellblock -> MR
            "Name": "Nom",
            "Title": "Titre",
            "Class": "Classe",
            "AttackRange": "Portée",
            "Armor": "Armure"
        }
    )

# === ONGLET 2 : FICHE DÉTAILLÉE ===
with tab2:
    if not df_filtered.empty:
        # Menu déroulant pour choisir le champion
        selected_champ_name = st.selectbox("Sélectionnez un champion :", df_filtered["Name"].unique())
        
        # Récupération de la ligne unique du champion
        champ = df_filtered[df_filtered["Name"] == selected_champ_name].iloc[0]
        
        st.divider()
        
        # Mise en page : Image à gauche, Radar et Infos à droite
        c1, c2 = st.columns([1, 2])
        
        with c1:
            # Affichage de l'image de chargement
            if pd.notna(champ.get("Image_Loading")):
                st.image(champ["Image_Loading"], use_container_width=True)
            else:
                st.warning("Image non disponible")
            
            # Bloc de Lore
            with st.expander("📖 Lire l'histoire", expanded=False):
                st.write(f"_{champ['Lore']}_")
            
        with c2:
            st.header(f"{champ['Name']} - {champ['Title']}")
            st.caption(f"Classe : **{champ['Class']}** | Difficulté : {champ.get('Rating_Difficulty', '?')}/3")
            
            # --- CRÉATION DU SPIDER CHART (RADAR) ---
            # On utilise les nouveaux noms de colonnes (AD, MR)
            values = [
                (champ["HP"] / 700) * 100,           # PV
                (champ["AD"] / 70) * 100,            # Attaque (AD)
                (champ["Armor"] / 40) * 100,         # Armure
                (champ["MR"] / 40) * 100,            # Res. Magique (MR)
                (champ["AttackRange"] / 650) * 100,  # Portée
                (champ["MoveSpeed"] / 355) * 100     # Vitesse
            ]
            
            # On clip les valeurs à 100 max pour le graphique
            values = [min(v, 100) for v in values]
            
            categories = ['PV', 'Attaque', 'Armure', 'Res. Magique', 'Portée', 'Vitesse']
            
            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=categories,
                fill='toself',
                name=champ['Name'],
                line_color='#C89B3C', 
                fillcolor='rgba(200, 155, 60, 0.5)'
            ))

            fig.update_layout(
                polar=dict(
                    radialaxis=dict(visible=True, range=[0, 100], showticklabels=False, linecolor='#444'),
                    bgcolor='rgba(0,0,0,0)'
                ),
                showlegend=False,
                margin=dict(l=40, r=40, t=20, b=20),
                height=300,
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )

            st.plotly_chart(fig, use_container_width=True)
            
            # --- CHIFFRES CLÉS (METRICS) ---
            cols_stats = st.columns(6)
            stats_raw = [
                ("PV", champ["HP"]), 
                ("AD", champ["AD"]),           
                ("ARM", champ["Armor"]), 
                ("MR", champ["MR"]),           
                ("Range", champ["AttackRange"]), 
                ("MS", champ["MoveSpeed"])
            ]
            
            for i, (label, val) in enumerate(stats_raw):
                cols_stats[i].metric(label, int(val))

        st.divider()
        
        # --- COMPÉTENCES ---
        st.subheader("⚔️ Compétences")
        cols_spells = st.columns(5)
        
        spells_info = [
            ("Passif", "Passive_Name", "Passive_Desc", "Passive_Icon"),
            ("Q", "Spell_Q_Name", "Spell_Q_Desc", "Spell_Q_Icon"),
            ("W", "Spell_W_Name", "Spell_W_Desc", "Spell_W_Icon"),
            ("E", "Spell_E_Name", "Spell_E_Desc", "Spell_E_Icon"),
            ("R", "Spell_R_Name", "Spell_R_Desc", "Spell_R_Icon"),
        ]

        for i, (key, name_col, desc_col, icon_col) in enumerate(spells_info):
            with cols_spells[i]:
                st.markdown(f"**{key}**")
                # Affichage image sort
                if pd.notna(champ.get(icon_col)):
                     st.image(champ[icon_col], width=50)
                else:
                    st.write("🚫")
                
                # Nom du sort
                st.caption(f"**{champ[name_col]}**")
                
                # Popover pour la description
                with st.popover("Voir Détails"):
                    st.markdown(f"**{champ[name_col]}**")
                    st.write(champ[desc_col])

        
    else:
        st.warning("Aucun champion ne correspond aux filtres actuels.")