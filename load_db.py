import time
import numpy as np
import psycopg
import voyageai
from dotenv import load_dotenv
from pgvector.psycopg import register_vector

from chunk_docs import build_chunks

load_dotenv()  # loads your keys from .env

HOST = "localhost"
PORT = 5433                    # our project database. NEVER 5432: that is your work database
EMBEDDING_MODEL = "voyage-3.5"
BATCH_SIZE = 10                # chunks sent to Voyage per request

if PORT == 5432:
    raise SystemExit("Port 5432 is your work database. Stopping.")

# --- 1. Prepare the chunks -------------------------------------------------
chunks = build_chunks()
print(f"Prepared {len(chunks)} chunks")

# --- 2. Turn each chunk into an embedding ----------------------------------
vo = voyageai.Client(max_retries=5)    # retries automatically if Voyage says "slow down"
texts = [f"{c['title']}\n{c['text']}" for c in chunks]

embeddings = []
for start in range(0, len(texts), BATCH_SIZE):
    batch = texts[start:start + BATCH_SIZE]
    result = vo.embed(batch, model=EMBEDDING_MODEL, input_type="document")
    time.sleep(60)
    embeddings.extend(result.embeddings)
    print(f"  embedded {len(embeddings)} of {len(texts)}")

dimension = len(embeddings[0])
print(f"Each embedding has {dimension} numbers")

# --- 3. Store everything in the database -----------------------------------
conn = psycopg.connect(
    host=HOST, port=PORT, dbname="postgres",
    user="postgres", password="localdev", autocommit=True,
)
register_vector(conn)

conn.execute("DROP TABLE IF EXISTS chunks")
conn.execute(f"""
    CREATE TABLE chunks (
        id serial PRIMARY KEY,
        title text,
        url text,
        file text,
        chunk_number int,
        text text,
        embedding vector({dimension})
    )
""")

for chunk, embedding in zip(chunks, embeddings):
    conn.execute(
        "INSERT INTO chunks (title, url, file, chunk_number, text, embedding) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (chunk["title"], chunk["url"], chunk["file"],
         chunk["chunk_number"], chunk["text"], np.array(embedding)),
    )

count = conn.execute("SELECT count(*) FROM chunks").fetchone()[0]
print(f"Stored {count} chunks in the database")
