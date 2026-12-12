from app.chunking import split_into_chunks


def test_short_test_is_one_chunk():
    assert split_into_chunks("hola mundo") == ["hola mundo"]


def test_blank_text_gives_no_chunks():
    assert split_into_chunks("   ") == []


def test_chunks_respect_max_size():
    chunks = split_into_chunks("palabra " * 500, max_chars=200, overlap=20)
    
    assert len(chunks) > 1
    assert all(len(c) <= 200 for c in chunks)


def test_no_words_is_lost():
    words = [f"p{i:03d}" for i in range(300)]
    chunks = split_into_chunks(" ".join(words), max_chars=200, overlap=20)
    joined = " ".join(chunks)

    assert all(w in joined for w in words)