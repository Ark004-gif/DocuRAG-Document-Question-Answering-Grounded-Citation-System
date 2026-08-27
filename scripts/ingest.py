import sys
import os
from pathlib import Path

# Add project root to sys.path
root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

from app.ingestion.service import ingest_document


def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/ingest.py <path_to_pdf>")
        sys.exit(1)

    pdf_path = sys.argv[1]

    if not os.path.exists(pdf_path):
        print(f"Error: File '{pdf_path}' not found.")
        sys.exit(1)

    print("==================================================")
    print(f"Starting Ingestion Pipeline for: {pdf_path}")
    print("==================================================")

    try:
        result = ingest_document(pdf_path)
        print("\n==================================================")
        print("INGESTION VERIFICATION METRICS")
        print("==================================================")
        print(f"Document:                {result['filename']}")
        print(f"Pages Extracted:         {result['number_of_pages']}")
        print(f"Chunks Generated:        {result['number_of_chunks']}")
        print(f"Embeddings Generated:    {result['embeddings_generated']}")
        print(f"ChromaDB Vectors Stored: {result['chroma_vectors_stored']}")
        print(f"Ingestion Time:          {result['ingestion_time_seconds']} seconds")
        print(f"Status:                  {result['status']}")
        print("==================================================")
    except Exception as e:
        print("\n==================================================")
        print(f"Ingestion Error: {str(e)}")
        print("==================================================")
        sys.exit(1)


if __name__ == "__main__":
    main()
