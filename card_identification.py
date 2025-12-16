# -*- coding: utf-8 -*-
import cv2 as cv
import pytesseract
import unidecode
import re

def normalize_text(text):
    """
    Converts text to lowercase, removes accents, and cleans up extra characters.
    """
    # Remove accents
    text = unidecode.unidecode(text)
    # Convert to lowercase
    text = text.lower()
    # Remove excessive punctuation/special characters (optional but helpful)
    text = re.sub(r'[^\w\s]', '', text)
    # Remove multiple spaces
    text = re.sub(r'\s+', ' ', text).strip()

    #print(f"Normalized Text: '{text}'")  # Debug print to see normalized text

    return text

# --- CONFIGURATION ---
tess_path = "/opt/homebrew/Cellar/tesseract/5.5.1/bin/tesseract"
tess_path = input("Enter the path of your tesseract : ")
pytesseract.pytesseract.tesseract_cmd = tess_path

# Mots-clés pour l'analyse
liste_mots_cles_identite = ["identite", "republique", "francaise", "carte nationale", "nationalite", "national"]
liste_mots_cles_etudiant = ["etudiant", "n° ine", "la rochelle", "universite", "services de la vie"]
liste_mots_cles_fidelite = ["fidelite", "carte de fidelite", "programme de fidelite"]

# Lecture de la vidéo avec la caméra
cap = cv.VideoCapture(0)

if not cap.isOpened():
    print("Erreur : Impossible d'ouvrir la caméra")
    exit()

print("--- MODE VIDÉO ACTIVÉ ---")
print("Cadrez votre carte.")
print("Appuyez sur 's' pour SCANNER (Lancer l'OCR)")
print("Appuyez sur 'q' pour QUITTER")
print("-------------------------")

while True:
    # Lecture de la frame (image vidéo)
    ret, frame = cap.read()
    if not ret:
        break

    # Copie pour affichage propre
    display_frame = frame.copy()

    # Prétraitement
    gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
    
    # Normalisation
    gray = cv.normalize(gray, None, 0, 255, cv.NORM_MINMAX)

    # Filtrage bruit
    gray = cv.medianBlur(gray, 5)

    # Binarisation Adaptative
    resultat = cv.adaptiveThreshold(
        gray, 
        255, 
        cv.ADAPTIVE_THRESH_GAUSSIAN_C, 
        cv.THRESH_BINARY_INV, 
        15, 
        15
    )

    # Morphologie
    rect_kernel = cv.getStructuringElement(cv.MORPH_RECT, (12, 10))
    dilation = cv.dilate(resultat, rect_kernel, iterations=1)

    # Contours
    contours, hierarchy = cv.findContours(dilation, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)

    # Filtrage visuel des contours pour l'utilisateur
    valid_contours = []
    for cnt in contours:
        x, y, w, h = cv.boundingRect(cnt)
        # Filtre de taille
        if w > 30 and h > 15 and w < 800 and h < 600:
            valid_contours.append((x, y, w, h))
            #cv.rectangle(display_frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

    # Affichage des fenêtres
    # cv.imshow('Vue Binarisation', dilation)
    cv.imshow('Scanner - Visez et appuyez sur S', display_frame)

    # Gestion des touches
    key = cv.waitKey(1) & 0xFF

    if key == ord('q'): # Quitter
        break
    
    elif key == ord('s'): # SCANNER
        print("\n--- ANALYSE EN COURS ... ---")
        
        # Écriture dans fichier
        with open("texte_reconnu.txt", "w") as f:
            f.write("")
        
        detected_text_full = []

        for (x, y, w, h) in valid_contours:
            # Padding (marge) pour aider Tesseract
            pad = 5
            roi = gray[max(0, y-pad):min(gray.shape[0], y+h+pad), 
                       max(0, x-pad):min(gray.shape[1], x+w+pad)]
            
            # OCR
            try:
                text = pytesseract.image_to_string(roi, config="--psm 7").strip()
                
                if len(text) > 2: # On ignore les déchets de 1 ou 2 caractères
                    detected_text_full.append(text)
                    print(f"Lu : {text}")
                    
                    # Écriture fichier
                    with open("texte_reconnu.txt", "a") as f:
                        f.write(text + "\n")
            except Exception as e:
                pass

        # Analyse des mots clés
        print("\n--- RÉSULTAT ANALYSE ---")
        found_id = False
        found_etu = False

        # On relit tout ce qu'on a trouvé
        for ligne in detected_text_full:
            ligne_lower = ligne.lower()
            ligne_lower = normalize_text(ligne_lower)
            
            if any(k in ligne_lower for k in liste_mots_cles_identite):
                print(f"IDENTITÉ trouvée via : '{ligne}'")
                found_id = True
            
            if any(k in ligne_lower for k in liste_mots_cles_etudiant):
                print(f"ÉTUDIANT trouvé via : '{ligne}'")
                found_etu = True
            
            if any(k in ligne_lower for k in liste_mots_cles_fidelite):
                print(f"CARTE DE FIDÉLITÉ trouvée via : '{ligne}'")

        if not found_id and not found_etu:
            if detected_text_full:
                print("Texte détecté mais aucun document spécifique reconnu.")
            print("Aucun document spécifique reconnu.")
        
        print("----------------------------")
        print("Prêt pour un nouveau scan (Appuyez sur 's')")

# Fermeture propre
cap.release()
cv.destroyAllWindows()