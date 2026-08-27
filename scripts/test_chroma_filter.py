import sys
from pathlib import Path
root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

import chromadb

client = chromadb.PersistentClient(path="./data/chroma")
collection = client.get_collection("documents")

# Query with where_document $contains filter
res = collection.get(where_document={"$contains": "EMP-00037"})
print("Found items with where_document contains EMP-00037:")
print("Count:", len(res["ids"]))
print("IDs:", res["ids"])
print("Metadatas:", res["metadatas"])
