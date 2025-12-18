import json
from sentence_transformers import SentenceTransformer
import pickle
import os

DATA_FILE = "shl_project/data/assessments.json"
EMBEDDING_FILE = "shl_project/data/embeddings.pkl"
MODEL_NAME = 'all-MiniLM-L6-v2'

def create_embeddings():
    print(f"Loading data from {DATA_FILE}...")
    with open(DATA_FILE, 'r') as f:
        data = json.load(f)
    
    print(f"Loading model {MODEL_NAME}...")
    model = SentenceTransformer(MODEL_NAME)
    
    # Prepare texts for embedding
    # We want to match queries against: Name + Description + Categories
    texts = []
    for item in data:
        # Construct a rich representation
        text = f"{item['name']} - {item['description']} - Keywords: {', '.join(item['categories'])}"
        texts.append(text)
        
    print("Generating embeddings...")
    embeddings = model.encode(texts, show_progress_bar=True)
    
    # Save both the embeddings and the model name for reproducibility
    with open(EMBEDDING_FILE, 'wb') as f:
        pickle.dump({'embeddings': embeddings, 'data': data, 'model_name': MODEL_NAME}, f)
        
    print(f"Embeddings saved to {EMBEDDING_FILE}")

if __name__ == "__main__":
    create_embeddings()
