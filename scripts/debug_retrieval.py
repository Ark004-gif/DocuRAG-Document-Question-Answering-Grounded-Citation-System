import sys
from pathlib import Path
root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

import chromadb
from app.retrieval.retriever import retrieve_chunks

client = chromadb.PersistentClient(path="./data/chroma")
collection = client.get_collection("documents")

# Inspect Page 5 chunks in ChromaDB
res = collection.get(where={"page_number": 5})
print("Page 5 chunks count in ChromaDB:", len(res["ids"]))
for idx, text in enumerate(res["documents"]):
    if "EMP-00037" in text:
        print("FOUND EMP-00037 in Page 5 chunk!")
        print("Chunk ID:", res["ids"][idx])
        print("Text snippet:", text[:200])

# Search vector similarity for exact query "EMP-00037" vs "What department does EMP-00037 belong to?"
print("\nVector Search for 'EMP-00037':")
search_1 = retrieve_chunks("EMP-00037", top_k=5)
for r in search_1:
    print(f"Page {r.page_number} | Score: {r.similarity_score} | ID: {r.chunk_id}")

print("\nVector Search for 'What department does EMP-00037 belong to?':")
search_2 = retrieve_chunks("What department does EMP-00037 belong to?", top_k=5)
for r in search_2:
    print(f"Page {r.page_number} | Score: {r.similarity_score} | ID: {r.chunk_id}")
