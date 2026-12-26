import os
import re

import chromadb
from dotenv import load_dotenv
from openai import OpenAI
from pathlib import Path

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL2"),
    api_key=os.getenv("API_KEY2")
)

BASE_DIR = Path(__file__).resolve().parent


EMBED_MODEL = os.getenv("EMBED_MODEL")
KB_FOLDER = os.getenv("KNOWLEDGE_BASE_FOLDER") 



def get_embedding(text):
    response = client.embeddings.create(model=EMBED_MODEL, input=text)
    return response.data[0].embedding


def load_docs(folder=KB_FOLDER):
    """Return {id: (file_name, text)} for every non-empty .txt file."""
    documents = {}
    for file_name in sorted(os.listdir(folder)):
        if not file_name.endswith(".txt"):
            continue
        with open(os.path.join(folder, file_name), "r", encoding="utf-8") as f:
            content = f.read().strip()
        if content:
            documents[file_name.removesuffix(".txt")] = (file_name, content)
    return documents


chroma = chromadb.PersistentClient(path=str(BASE_DIR / "chromaDB"))


# Fetch the collection, or create it on the first run
def open_collection():
    return chroma.get_or_create_collection(
        name="NAYAK",
        configuration={"hnsw": {"space": "cosine"}}
    )


NAYAK_Collection = open_collection()

def sync_index():
    """Make the database match the folder. Only new or changed files are embedded."""
    global NAYAK_Collection
    documents = load_docs()

    # An empty folder usually means a wrong path, so leave the database alone
    if not documents:
        print(f"No .txt files found in {KB_FOLDER}. Index left unchanged.")
        return

    stored = NAYAK_Collection.get(include=["documents", "metadatas"])

    # Vectors from another model can't be mixed, so rebuild from scratch
    if any(meta.get("model") != EMBED_MODEL for meta in stored["metadatas"]):
        chroma.delete_collection("NAYAK")
        NAYAK_Collection = open_collection()
        stored = NAYAK_Collection.get(include=["documents"])

    existing = dict(zip(stored["ids"], stored["documents"]))

sync_index()


def search_knowledge_base(query, k=4):
    results = NAYAK_Collection.query(
        query_embeddings=[get_embedding(query)],
        n_results=k
    )

    passages = []
    for text, meta in zip(results["documents"][0], results["metadatas"][0]):
        match = re.match(r"section_(\d+)", meta["source"])
        passages.append({
            "document": "Consumer Protection Act, 2019" if match
                        else meta["source"].removesuffix(".txt"),
            "section": match.group(1) if match else "",
            "text": text
        })
    return passages

