from pathlib import Path

MAX_CHARS = 1500  # target maximum size of each chunk, in characters

# Things to skip while chunking (your saved files are not changed)
STOP_AT = "ICD-10-CM Codes that Support Medical Necessity"  # ignore everything after this heading
JUNK_LINES = {"Expand All | Collapse All"}                  # website clutter


def clean_body(lines):
    """Keep the useful text: drop website clutter and stop at the code lists."""
    kept = []
    for line in lines:
        if line.strip().lower() == STOP_AT.lower():
            break
        if line.strip() in JUNK_LINES:
            continue
        kept.append(line)
    return "\n".join(kept)


def load_documents(folder="docs"):
    """Read every .txt file in the folder. Line 1 = title, line 2 = web address."""
    documents = []
    for path in sorted(Path(folder).glob("*.txt")):
        lines = path.read_text(encoding="utf-8").splitlines()
        documents.append({
            "file": path.name,
            "title": lines[0].strip(),
            "url": lines[1].strip(),
            "body": clean_body(lines[2:]),
        })
    return documents


def split_into_chunks(text, max_chars=MAX_CHARS):
    """Cut text into chunks, never splitting in the middle of a line."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    chunks = []
    current = []        # the lines in the chunk we're building
    current_size = 0
    for line in lines:
        if current and current_size + len(line) > max_chars:
            chunks.append("\n".join(current))   # chunk is full: save it
            current = [current[-1]]             # overlap: start the next one
            current_size = len(current[0])      # with the last line
        current.append(line)
        current_size += len(line) + 1
    if current:
        chunks.append("\n".join(current))
    return chunks


def build_chunks():
    """Chunk every document and remember where each chunk came from."""
    all_chunks = []
    for doc in load_documents():
        pieces = split_into_chunks(doc["body"])
        for number, piece in enumerate(pieces, start=1):
            all_chunks.append({
                "title": doc["title"],
                "url": doc["url"],
                "file": doc["file"],
                "chunk_number": number,
                "text": piece,
            })
    return all_chunks


if __name__ == "__main__":
    chunks = build_chunks()
    for doc in load_documents():
        count = sum(1 for c in chunks if c["file"] == doc["file"])
        print(f"{doc['file']}: {count} chunks")
    sizes = [len(c["text"]) for c in chunks]
    print(f"\nTotal: {len(chunks)} chunks, average {sum(sizes) // len(sizes)} characters")

    # Show the LAST chunk of the first document, to see where the text now ends
    first_file = chunks[0]["file"]
    last_chunk = [c for c in chunks if c["file"] == first_file][-1]
    print(f"\n--- Last chunk of {first_file} ---")
    print(last_chunk["text"])
