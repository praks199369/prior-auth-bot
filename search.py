import numpy as np
import psycopg
import voyageai
from dotenv import load_dotenv
from pgvector.psycopg import register_vector

load_dotenv()

question = input("Ask a question: ")

# Turn the question into numbers, the same way as the chunks
vo = voyageai.Client(max_retries=5)
result = vo.embed([question], model="voyage-3.5", input_type="query")
query_vector = np.array(result.embeddings[0])

conn = psycopg.connect(
    host="localhost", port=5433, dbname="postgres",
    user="postgres", password="localdev",
)
register_vector(conn)

# Find the 3 chunks closest in meaning
rows = conn.execute(
    """
    SELECT title, chunk_number, text, embedding <=> %s AS distance
    FROM chunks
    ORDER BY distance
    LIMIT 3
    """,
    (query_vector,),
).fetchall()

for title, number, text, distance in rows:
    print(f"\n--- {title} (chunk {number}), distance {distance:.3f} ---")
    print(text[:500])
