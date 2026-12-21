import os
import psycopg
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

# 1. Database check
with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
    rows = conn.execute(
        "select table_name from information_schema.tables "
        "where table_schema = 'public' order by 1"
    ).fetchall()
    print("Tables:", [r[0] for r in rows])

    ext = conn.execute(
        "select extname from pg_extension where extname = 'vector'"
    ).fetchone()
    print("pgvector enabled:", bool(ext))

# 2. Embeddings check
client = genai.Client()  # reads GEMINI_API_KEY from the environment
result = client.models.embed_content(
    model=os.environ["EMBEDDING_MODEL"],
    contents="Can I get my money back?",
    config=types.EmbedContentConfig(
        output_dimensionality=int(os.environ["EMBEDDING_DIMENSIONS"])
    ),
)
print("Embedding dimensions:", len(result.embeddings[0].values))