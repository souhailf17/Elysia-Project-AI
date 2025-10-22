🧠 Elysia Project AI — Moteur de Recherche Juridique Intelligent

Ce projet implémente un moteur de recherche sémantique sur un corpus de textes juridiques marocains, basé sur Weaviate et des embeddings multilingues (arabe & français).
L’objectif est de permettre des recherches intelligentes sur les lois, décrets et arrêtés officiels.

------------------------------------------------------------
🚀 FONCTIONNALITÉS
------------------------------------------------------------
- Indexation de 3000 textes juridiques (fichier .pkl)
- Recherche sémantique multilingue (arabe et français)
- Filtrage possible par année
- Affichage des résultats avec score de similarité
- Stockage vectoriel via Weaviate
- Encodage des textes avec SentenceTransformer (multilingual-e5-large)

------------------------------------------------------------
🧩 ARCHITECTURE DU PROJET
------------------------------------------------------------
Elysia-Project-AI/
│
├── ingest_to_weaviate.py       # Script d’ingestion du fichier .pkl dans Weaviate
├── check_data.py                # Vérifie que les données sont bien enregistrées
├── test_query_weaviate.py       # Permet de faire des requêtes sémantiques
├── requirements.txt             # Dépendances Python
├── data/
│   └── legal_texts.pkl          # Fichier de données juridiques
└── README.txt                   # Documentation du projet

------------------------------------------------------------
⚙️ INSTALLATION
------------------------------------------------------------

1️⃣ Cloner le projet :
git clone https://github.com/souhailf17/Elysia-Project-AI.git
cd Elysia-Project-AI

2️⃣ Créer un environnement virtuel :
python -m venv .venv
.venv\Scripts\activate

3️⃣ Installer les dépendances :
pip install -r requirements.txt

4️⃣ Lancer Weaviate avec Docker :
docker run -d --name legal_chatbot-weaviate-1 \
-p 8080:8080 -p 50051:50051 \
semitechnologies/weaviate:1.27.0 \
--host 0.0.0.0 --port 8080 --grpc-port 50051 --scheme http

------------------------------------------------------------
🧠 INGESTION DES TEXTES DANS WEAVIATE
------------------------------------------------------------
Exécuter :
python ingest_to_weaviate.py

Ce script :
- Charge le fichier legal_texts.pkl
- Génère un embedding pour chaque résumé (summary)
- Crée la collection LegalTexts dans Weaviate
- Insère tous les documents avec leurs vecteurs

Résultat attendu :
✅ Fichier chargé : 3000 enregistrements
✅ Import terminé : 3000 documents insérés
📊 Total enregistré (aggregate): 3000

------------------------------------------------------------
🔍 VÉRIFICATION DU STOCKAGE
------------------------------------------------------------
Exécuter :
python check_data.py

Affiche un aperçu :
📊 Nombre total de textes enregistrés : 3000

Texte 1:
Numéro :
Sujet : Sécurité alimentaire
Date : 2023-09-14
Résumé : Loi fixant les conditions sanitaires applicables à la production et à la commercialisation...

------------------------------------------------------------
🤖 RECHERCHE SÉMANTIQUE
------------------------------------------------------------
Exécuter :
python test_query_weaviate.py

Tu peux poser des questions en arabe ou français, par exemple :

🇫🇷 En français :
cherche les lois concernant la sécurité alimentaire

🇲🇦 En arabe :
ابحث عن القوانين المتعلقة بالأمن الغذائي

Exemple de sortie :
=== Résultats de la recherche ===

Texte 1:
📊 Score de similarité : 0.9123
📅 Date : 2023-09-14
📁 Sujet : Sécurité sanitaire des aliments
🧾 Résumé : Loi fixant les conditions sanitaires applicables à la préparation, au conditionnement et à la commercialisation...

------------------------------------------------------------
🧪 FICHIERS PRINCIPAUX
------------------------------------------------------------
ingest_to_weaviate.py :
Charge les textes depuis le fichier .pkl, crée les vecteurs via le modèle intfloat/multilingual-e5-large,
et les insère dans la collection LegalTexts.

check_data.py :
Affiche le nombre total de textes enregistrés dans Weaviate et un aperçu des premiers.

test_query_weaviate.py :
Permet de poser des questions multilingues et retourne les lois les plus pertinentes selon le sens.

------------------------------------------------------------
🧰 TECHNOLOGIES UTILISÉES
------------------------------------------------------------
Python 3.11+
Weaviate v4
Sentence Transformers
Docker
TQDM / Pandas

------------------------------------------------------------
🧾 AUTEUR
------------------------------------------------------------
Souhail Fairadi
Exercice d'évaluation — Chatbot juridique avec Elysia Ai
Année : 2025

------------------------------------------------------------
💡 NOTES
------------------------------------------------------------
- Si les résultats paraissent identiques, vérifier que le champ summary contient bien du texte.
- Pour améliorer la précision, il est possible de combiner les champs summary + subject.
- Les embeddings sont normalisés (cosine similarity stable).

------------------------------------------------------------
📘 FUTURES ÉVOLUTIONS
------------------------------------------------------------
- Interface web en Streamlit pour recherche interactive
- Résumés automatiques des lois via LLM

