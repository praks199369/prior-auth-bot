import anthropic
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
    LIMIT 5
    """,
    (query_vector,),
).fetchall()

for title, number, text, distance in rows:
    print(f"\n--- {title} (chunk {number}), distance {distance:.3f} ---")
    print(text[:500])
context = "\n\n".join(
    f"[{title}, chunk {number}]\n{text}" for title, number, text, distance in rows
)

client = anthropic.Anthropic()
response = client.messages.create(
    model="claude-sonnet-5-6",
    max_tokens=2000,
    system=(
        "Answer using only the coverage passages provided. "
        "Cite the document and chunk for each point. "
        "If the passages don't contain the answer, say so."
    ),
    messages=[{"role": "user", "content": f"Passages:\n{context}\n\nQuestion: {question}"}],
)

print("\n=== ANSWER ===")
for block in response.content:
    if block.type == "text":
        print(block.text)
