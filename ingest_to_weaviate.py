import pickle
import time
from tqdm import tqdm
from sentence_transformers import SentenceTransformer
import weaviate
from weaviate.classes.config import Property, DataType
from weaviate.classes.config import Configure

DATA_PKL = "data/legal_texts.pkl"
COLLECTION = "LegalTexts"

# --- Connexion Weaviate (v4 helper) ---
client = weaviate.connect_to_local(host="localhost", port=8080, grpc_port=50051)

# --- Supprimer collection si existe ---
existing = client.collections.list_all()
if COLLECTION in existing:
    client.collections.delete(COLLECTION)

# --- Définition du schéma ---
props = [
    Property(name="filename", data_type=DataType.TEXT),
    Property(name="law_number", data_type=DataType.TEXT),
    Property(name="law_text", data_type=DataType.TEXT),
    Property(name="document_type", data_type=DataType.TEXT),
    Property(name="page_number", data_type=DataType.INT),
    Property(name="subject", data_type=DataType.TEXT),
    Property(name="signatures", data_type=DataType.TEXT),
    Property(name="keywords", data_type=DataType.TEXT_ARRAY),
    Property(name="summary", data_type=DataType.TEXT),
    Property(name="date", data_type=DataType.DATE),
    Property(name="references", data_type=DataType.TEXT_ARRAY),
]

client.collections.create(
    name=COLLECTION,
    properties=props,
    vectorizer_config=None,
    vector_index_config=Configure.VectorIndex.hnsw(),
)

coll = client.collections.get(COLLECTION)

# --- Charger le pickle (liste de dicts attendu) ---
with open(DATA_PKL, "rb") as f:
    data = pickle.load(f)

print(f"✅ Fichier chargé : {len(data)} enregistrements")

# --- Modèle d'embedding ---
model = SentenceTransformer("intfloat/multilingual-e5-large")

# --- Helpers ---
def norm_keys(rec):
    """Retourne un dict avec clés normalisées (minuscules, sans espaces)."""
    out = {}
    if not isinstance(rec, dict):
        return out
    for k, v in rec.items():
        nk = str(k).strip().lower().replace(" ", "_").replace("-", "_")
        out[nk] = v
    return out

def choose_text(rec_norm):
    """Choisit le texte le plus pertinent pour générer l'embedding."""
    # Priorité au résumé s'il existe
    if rec_norm.get("summary") and str(rec_norm["summary"]).strip():
        return str(rec_norm["summary"]).strip()
    # Sinon le texte de loi complet
    if rec_norm.get("law_text") and str(rec_norm["law_text"]).strip():
        return str(rec_norm["law_text"]).strip()
    # Sinon le sujet
    if rec_norm.get("subject") and str(rec_norm["subject"]).strip():
        return str(rec_norm["subject"]).strip()
    # Sinon les mots-clés
    if rec_norm.get("keywords"):
        return ", ".join(map(str, rec_norm["keywords"]))
    return None


# --- Choisir la méthode d'insertion compatible (essayer coll.data.insert puis fallback) ---
use_coll_insert = hasattr(coll, "data") and hasattr(coll.data, "insert")
use_client_data_object = hasattr(client, "data_object") and hasattr(client.data_object, "create")

inserted = 0
start_time = time.time()

for rec in tqdm(data, desc="Inserting"):
    rec_norm = norm_keys(rec)
    text = choose_text(rec_norm)
    if not text:
        continue

    vector = model.encode(text, normalize_embeddings=True).tolist()

    obj = {
        "filename": str(rec_norm.get("filename", rec_norm.get("file_name", ""))) or "",
        "law_number": str(rec_norm.get("law_number", rec_norm.get("law_no", ""))) or "",
        "law_text": str(rec_norm.get("law_text", rec_norm.get("lawtext", ""))) or text,
        "document_type": str(rec_norm.get("document_type", "")) or "",
        "page_number": None,
        "subject": str(rec_norm.get("subject", "")) or "",
        "signatures": str(rec_norm.get("signatures", "")) or "",
        "keywords": [k.strip() for k in str(rec_norm.get("keywords", "")).split(",") if k.strip()],
        "summary": str(rec_norm.get("summary", "")) or "",
        "date": str(rec_norm.get("date", rec_norm.get("publication_date", ""))) or "",
        "references": [r.strip() for r in str(rec_norm.get("references_to_other_laws", rec_norm.get("references", ""))).split(",") if r.strip()],
    }

    # page_number safe convert
    try:
        pn = rec_norm.get("page_number")
        if pn is not None and pn != "" and str(pn).lower() != "nan":
            obj["page_number"] = int(float(pn))
    except Exception:
        obj["page_number"] = None

    # Insert using the available API
    try:
        if use_coll_insert:
            coll.data.insert(properties=obj, vector=vector)
        elif use_client_data_object:
            client.data_object.create(data_object=obj, class_name=COLLECTION, vector=vector)
        else:
            # Last fallback: try client.data.create if present
            if hasattr(client, "data") and hasattr(client.data, "create"):
                client.data.create(data_object=obj, class_name=COLLECTION, vector=vector)
            else:
                raise RuntimeError("No supported insert API found on Weaviate client.")
        inserted += 1
    except Exception as e:
        print(f"⚠️ Erreur insertion (ignored): {e}")
        continue

elapsed = time.time() - start_time
print(f"✅ Import terminé : {inserted} documents insérés en {elapsed:.1f}s")

# --- Verification rapide ---
try:
    agg = coll.aggregate.over_all(total_count=True)
    print("📊 Total enregistré (aggregate):", agg.total_count)
except Exception:
    try:
        # fallback GraphQL simple count via query if aggregate not available
        res = client.query.get(COLLECTION, ["_additional {id}"]).with_limit(1).do()
        print("ℹ️ Vérification basique effectuée (GraphQL).")
    except Exception:
        print("⚠️ Impossible de vérifier automatiquement le compteur.")

client.close()
