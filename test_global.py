import os
import pytest
from streamlit.testing.v1 import AppTest

# ==========================================
# ⚙️ CONFIGURATION DES NOMS DE FICHIERS
# ==========================================

PAGE_FORGE = "pages/2_Forge de Doran.py"
PAGE_LABO  = "pages/4_Labo de Singed.py"

# Fichiers modèles requis
MODEL_PRIX = "lol_price_model_rf.pkl"
MODEL_CHAMP = "lol_champ_model_LDA.pkl"

# Temps max pour laisser la page charger (évite l'erreur "Timed Out")
TIMEOUT = 10

# ==========================================
# 🧪 TESTS POUR : 2_Forge de Doran.py
# ==========================================

def test_forge_01_files():
    """Vérifie que la page et le modèle de prix existent."""
    assert os.path.exists(PAGE_FORGE), f"❌ Fichier page introuvable : {PAGE_FORGE}"
    assert os.path.exists(MODEL_PRIX), f"❌ Modèle introuvable : {MODEL_PRIX}"

def test_forge_02_loading():
    """Vérifie que la Forge s'ouvre sans crasher."""
    at = AppTest.from_file(PAGE_FORGE)
    at.run(timeout=TIMEOUT)
    assert not at.exception, f"Crash au démarrage de la Forge : {at.exception}"
    assert "Estimateur" in at.title[0].value

def test_forge_03_prediction():
    """Test une estimation de prix."""
    at = AppTest.from_file(PAGE_FORGE)
    at.run(timeout=TIMEOUT)

    # Si des champs sont présents (AD, AP, etc.)
    if len(at.number_input) > 0:
        # On remplit le premier champ trouvé avec 50
        at.number_input[0].set_value(50).run(timeout=TIMEOUT)
    
    # On clique sur le bouton "Estimer"
    if len(at.button) > 0:
        at.button[0].click().run(timeout=TIMEOUT)
        
        # On vérifie qu'on a un succès (Message vert)
        assert len(at.success) > 0, "Pas de résultat affiché après le clic."
        assert "Prix Estimé" in at.success[0].value

# ==========================================
# 🧪 TESTS POUR : 4_Labo de Singed.py
# ==========================================

def test_labo_01_files():
    """Vérifie que la page et le modèle champion existent."""
    assert os.path.exists(PAGE_LABO), f"❌ Fichier page introuvable : {PAGE_LABO}"
    assert os.path.exists(MODEL_CHAMP), f"❌ Modèle introuvable : {MODEL_CHAMP}"

def test_labo_02_loading():
    """Vérifie que le Labo s'ouvre sans crasher."""
    at = AppTest.from_file(PAGE_LABO)
    at.run(timeout=TIMEOUT)
    assert not at.exception, f"Crash au démarrage du Labo : {at.exception}"
    assert "Labo de Singed" in at.title[0].value

def test_labo_03_prediction_form():
    """Test le formulaire de classification."""
    at = AppTest.from_file(PAGE_LABO)
    at.run(timeout=TIMEOUT)

    # Dans le Labo, tu utilises des sliders. On en bouge un.
    if len(at.slider) > 0:
        # On met une valeur arbitraire
        at.slider[0].set_value(500).run(timeout=TIMEOUT)

    # Le bouton est dans un formulaire, mais AppTest le voit comme un bouton normal.
    if len(at.button) > 0:
        at.button[0].click().run(timeout=TIMEOUT)
        
        # Vérification 1 : Le verdict (Succès)
        assert len(at.success) > 0, "Le verdict (C'est un X) ne s'est pas affiché."
        
        # Vérification 2 : Le graphique (Plotly)
        assert len(at.plotly_chart) > 0, "Le graphique camembert ne s'est pas affiché."

def test_labo_04_knn_images():
    """Vérifie si les sosies (KNN) s'affichent."""
    # Ce test ne marche que si le fichier KNN existe
    if not os.path.exists("knn_data.pkl"):
        pytest.skip("Pas de knn_data.pkl, test sauté.")

    at = AppTest.from_file(PAGE_LABO)
    at.run(timeout=TIMEOUT)
    
    # On clique pour lancer l'analyse
    if len(at.button) > 0:
        at.button[0].click().run(timeout=TIMEOUT)
        
        # On regarde s'il y a des images (les champions sosies)
        # Note : Il y a aussi l'image de titre, donc on vérifie qu'il y en a au moins 2
        assert len(at.image) > 1, "Les images des champions similaires ne sont pas apparues."
        
        
        # ==========================================
# 🧪 TESTS POUR : 1_Inventaire de LeBlanc.py
# ==========================================

def test_inventaire_simple():
    """Vérifie que l'inventaire charge le CSV et affiche le tableau."""
    PAGE_INVENTAIRE = "pages/1_Inventaire de LeBlanc.py" # Vérifie que le nom est exact

    # 1. Le fichier existe ?
    assert os.path.exists(PAGE_INVENTAIRE), f"Page introuvable : {PAGE_INVENTAIRE}"

    # 2. Lancement
    at = AppTest.from_file(PAGE_INVENTAIRE)
    at.run(timeout=10)

    # 3. Vérifications de base (Smoke Test)
    assert not at.exception, f"L'inventaire a crashé : {at.exception}"
    
    # On vérifie qu'un tableau est bien visible
    assert len(at.dataframe) > 0, "Le tableau de données ne s'affiche pas."


# ==========================================
# 🧪 TESTS POUR : 3_Bestaire de Rengar
# ==========================================

def test_autre_page_simple():
    """Test pour la dernière page de tableau."""
    # 👇 REMPLACE CECI PAR LE VRAI NOM DE TON AUTRE PAGE
    PAGE_AUTRE = "pages/3_Bestaire de Rengar.py" 

    # 1. Le fichier existe ?
    assert os.path.exists(PAGE_AUTRE), f"Page introuvable : {PAGE_AUTRE}"

    # 2. Lancement
    at = AppTest.from_file(PAGE_AUTRE)
    at.run(timeout=10)

    # 3. Vérifications
    assert not at.exception, f"La page a crashé : {at.exception}"
    
    # On vérifie qu'un tableau (ou métrique) est visible
    assert len(at.dataframe) > 0, "Le tableau ne s'affiche pas."