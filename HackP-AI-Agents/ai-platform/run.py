"""
Local Development Server — Runs without Docker
"""

import os
import sys
from pathlib import Path

# Load .env file
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        load_dotenv(env_path)
        print(f"✓ Loaded .env from {env_path}")
    else:
        print("⚠ No .env file found. Copy .env.example to .env and add your NIM_API_KEY")
except ImportError:
    print("⚠ python-dotenv not installed. Run: pip install python-dotenv")

# Check NIM_API_KEY
nim_key = os.environ.get("NIM_API_KEY", "")
if not nim_key or nim_key.startswith("nvapi-xxx"):
    print()
    print("=" * 60)
    print("ERROR: NIM_API_KEY not configured!")
    print()
    print("1. Copy .env.example to .env")
    print("2. Get your API key at: https://build.nvidia.com/nim")
    print("3. Set NIM_API_KEY in .env file")
    print("=" * 60)
    print()
    sys.exit(1)

import uvicorn

# Show configured API keys
print()
print("=" * 60)
print("ACPIA — AI Platform (Local Development)")
print("=" * 60)
print()
print("API Keys:")
print(f"  ✓ Default:        {nim_key[:12]}...")
reasoning_key = os.environ.get("NIM_API_KEY_REASONING", "")
fast_key = os.environ.get("NIM_API_KEY_FAST", "")
multimodal_key = os.environ.get("NIM_API_KEY_MULTIMODAL", "")
embedding_key = os.environ.get("NIM_API_KEY_EMBEDDING", "")
audio_key = os.environ.get("NIM_API_KEY_AUDIO", "")
specialized_key = os.environ.get("NIM_API_KEY_SPECIALIZED", "")

if reasoning_key: print(f"  ✓ Reasoning:      {reasoning_key[:12]}...")
else: print(f"  ○ Reasoning:      (using default)")
if fast_key: print(f"  ✓ Fast:           {fast_key[:12]}...")
else: print(f"  ○ Fast:           (using default)")
if multimodal_key: print(f"  ✓ Multimodal:     {multimodal_key[:12]}...")
else: print(f"  ○ Multimodal:     (using default)")
if embedding_key: print(f"  ✓ Embedding:      {embedding_key[:12]}...")
else: print(f"  ○ Embedding:      (using default)")
if audio_key: print(f"  ✓ Audio:          {audio_key[:12]}...")
else: print(f"  ○ Audio:          (using default)")
if specialized_key: print(f"  ✓ Specialized:    {specialized_key[:12]}...")
else: print(f"  ○ Specialized:    (using default)")

print()
print("Databases:")
print(f"  ✓ PostgreSQL: {os.environ.get('POSTGRES_HOST', 'localhost')}:{os.environ.get('POSTGRES_PORT', '5432')}")
print(f"  ✓ MongoDB: {os.environ.get('MONGO_HOST', 'localhost')}:{os.environ.get('MONGO_PORT', '27017')}")
print(f"  ✓ Neo4j: {os.environ.get('NEO4J_URI', 'bolt://localhost:7687')}")
print(f"  ✓ Qdrant: {os.environ.get('QDRANT_HOST', 'localhost')}:{os.environ.get('QDRANT_PORT', '6333')}")
print(f"  ✓ Redis: {os.environ.get('REDIS_HOST', 'localhost')}:{os.environ.get('REDIS_PORT', '6379')}")
print(f"  ✓ MinIO: {os.environ.get('MINIO_ENDPOINT', 'localhost:9000')}")
print()
print("Starting server on http://localhost:8000")
print("=" * 60)
print()

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
