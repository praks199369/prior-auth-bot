# Prior Auth Coverage Bot (demo)

Answers questions about Medicare coverage for MRA, citing the source passages.

## How it works
1. Coverage documents are split into chunks
2. Voyage turns each chunk into an embedding, stored in Postgres (pgvector)
3. A question pulls the 5 closest chunks
4. Claude answers using only those chunks

## Documents (not included)
From the CMS Medicare Coverage Database: NCD 220.2, LCD L34865, Article A56805.
Save them as text files in `docs/`.

## Setup
    docker run -d --name rag-db -e POSTGRES_PASSWORD=localdev -p 5433:5432 pgvector/pgvector:pg16
    docker exec rag-db psql -U postgres -c "CREATE EXTENSION vector"
    pip install -r requirements.txt
    # add ANTHROPIC_API_KEY and VOYAGE_API_KEY to .env
    python load_db.py
    python ask.py

## Early tests
- Headache alone to rule out aneurysm: said this does not justify MRA
- Knee replacement: said the passages do not cover it

## Limitations
Demo only. Public documents, no patient data. Not for real coverage decisions.

## Planned
More test questions, ICD-10 lookup, FHIR mapping
