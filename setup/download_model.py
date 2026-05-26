"""
Pre-download the sentence-transformers embedding model.

Run this once to cache the model locally so the API starts instantly
without needing to download on first request.

Usage:
    python setup/download_model.py
"""

import os
import sys

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
CACHE_DIR  = os.path.join(os.path.expanduser("~"), ".cache", "sentence_transformers")

print("=" * 60)
print("Kisan AI — Embedding Model Downloader")
print("=" * 60)
print(f"\nModel : {MODEL_NAME}")
print(f"Cache : {CACHE_DIR}")
print(f"\n⏳ Downloading (~420MB) — please wait...\n")

try:
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(
        MODEL_NAME,
        cache_folder=CACHE_DIR,
        device="cpu"
    )

    # Quick test
    test_embedding = model.encode("टमाटर में कीड़े लग गए हैं", normalize_embeddings=True)
    print(f"\n✅ Model downloaded and verified!")
    print(f"   Embedding dimension : {len(test_embedding)}")
    print(f"   Cache location      : {CACHE_DIR}")
    print(f"\n🎉 Done! The API will now start instantly without downloading.")

except ImportError:
    print("\n❌ sentence-transformers not installed.")
    print("   Run: pip install -r requirements.txt")
    sys.exit(1)
except Exception as e:
    print(f"\n❌ Error: {e}")
    sys.exit(1)
