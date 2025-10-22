from sentence_transformers import SentenceTransformer
import weaviate

# --- Connexion à Weaviate ---
client = weaviate.connect_to_local(
    host="localhost",
    port=8080,
    grpc_port=50051,
)

COLLECTION = "LegalTexts"

# --- Charger le modèle ---
model = SentenceTransformer("intfloat/multilingual-e5-large")

# --- Entrer la requête ---
query = input("🔎 Entrez votre question (arabe ou français) : ").strip()
if not query:
    print("❌ Veuillez entrer une question.")
    client.close()
    exit()

# --- Encoder la requête ---
query_vector = model.encode(f"query: {query}", normalize_embeddings=True).tolist()

# --- Obtenir la collection ---
coll = client.collections.get(COLLECTION)

# --- Requête vectorielle ---
response = coll.query.near_vector(
    near_vector=query_vector,
    limit=5,
    return_properties=["law_number", "subject", "summary", "date"],
    return_metadata=["distance"]
)

# --- Affichage des résultats ---
print("\n=== Résultats de la recherche ===")

if not response.objects:
    print("Aucun texte trouvé.")
else:
    for i, obj in enumerate(response.objects, 1):
        props = obj.properties
        metadata = obj.metadata

        subject = props.get("subject")
        # --- Correction d'affichage ---
        if isinstance(subject, list):
            subject = ", ".join(str(s) for s in subject)
        elif subject is None:
            subject = "(non spécifié)"

        print(f"\nTexte {i}:")
        print(f"📊 Score de similarité : {1 - metadata.distance:.4f}")
        print(f"📅 Date : {props.get('date')}")
        print(f"📁 Sujet : {subject}")
        print(f"🧾 Résumé : {str(props.get('summary', ''))[:400]} ...")

client.close()
