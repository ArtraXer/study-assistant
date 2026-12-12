def split_into_chunks(text: str, max_chars: int = 800, overlap: int = 100) -> list[str]:
    text = text.strip()
    chunks: list[str] = []
    start = 0

    while start < len(text):
        end = min(start + max_chars, len(text))

        if end < len(text):
            # cortar en el último espacio para no partir palabras
            cut = text.rfind(" ", start, end)

            if cut > start + max_chars // 2:
                end = cut

        chunks.append(text[start:end].strip())

        if end >= len(text):
            break

        start = max(end - overlap, start + 1)

    return [c for c in chunks if c]