import weaviate

# --- Connexion à Weaviate ---
client = weaviate.connect_to_local(
    host="localhost",
    port=8080,
    grpc_port=50051,
)

COLLECTION = "LegalTexts"

# --- Vérifier si la collection existe ---
collections = client.collections.list_all()
if COLLECTION not in collections:
    print(f"❌ La collection '{COLLECTION}' n'existe pas.")
    client.close()
    exit()

# --- Obtenir la collection ---
coll = client.collections.get(COLLECTION)

# --- Compter les objets stockés ---
try:
    agg = coll.aggregate.over_all(total_count=True)
    print(f"📊 Nombre total de textes enregistrés : {agg.total_count}")
except Exception as e:
    print("⚠️ Erreur lors du comptage :", e)
    client.close()
    exit()

# --- Afficher un aperçu de quelques textes ---
try:
    result = coll.query.fetch_objects(limit=5, return_properties=[
        "law_number", "subject", "summary", "law_text", "date"
    ])
    print("\n=== Aperçu des premiers textes ===")
    for i, obj in enumerate(result.objects, 1):
        props = obj.properties
        print(f"\nTexte {i}:")
        print("Numéro :", props.get("law_number"))
        print("Sujet :", props.get("subject"))
        print("Date :", props.get("date"))
        print("Résumé :", str(props.get("summary", ''))[:200], "...")
except Exception as e:
    print("⚠️ Erreur lors de la récupération des objets :", e)

client.close()
