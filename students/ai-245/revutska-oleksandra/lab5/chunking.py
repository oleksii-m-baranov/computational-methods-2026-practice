"""Розбиття текстових документів на чанки для RAG."""

from pathlib import Path
import re


def split_fixed(text, size, overlap=0):
    """Розбиває текст на чанки фіксованого розміру."""

    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("Некоректний size або overlap")

    step = size - overlap

    return [
        text[i:i + size]
        for i in range(0, len(text), step)
        if text[i:i + size].strip()
    ]


def split_paragraphs(text, size):
    """Розбиває текст за абзацами та об'єднує їх."""

    if size <= 0:
        raise ValueError("Розмір чанка має бути додатним")

    parts = [
        p.strip()
        for p in re.split(r"\n\s*\n", text)
        if p.strip()
    ]

    chunks = []
    current = ""

    for part in parts:
        if current and len(current) + 2 + len(part) > size:
            chunks.append(current)
            current = part
        else:
            current = (
                current + "\n\n" + part
                if current else part
            )

    if current:
        chunks.append(current)

    return chunks


def load_documents(doc_dirs):
    """Завантажує TXT-документи із заданих каталогів."""

    documents = []

    for directory in doc_dirs:
        for path in sorted(Path(directory).glob("*.txt")):
            text = path.read_text(
                encoding="utf-8-sig"
            ).strip()

            if not text:
                continue

            title = text.split("\n", 1)[0].strip()

            documents.append({
                "source": path.name,
                "title": title,
                "text": text,
            })

    return documents


def make_chunks(
    documents,
    method="paragraphs",
    size=800,
    overlap=0,
    with_title=False,
):
    """Створює чанки з метаданими джерела."""

    chunks = []

    for document in documents:
        if method == "fixed":
            parts = split_fixed(
                document["text"], size, overlap
            )

        elif method == "paragraphs":
            parts = split_paragraphs(
                document["text"], size
            )

        else:
            raise ValueError(
                f"Невідомий метод: {method}"
            )

        for number, part in enumerate(parts):
            if with_title and not part.startswith(
                document["title"]
            ):
                part = document["title"] + "\n" + part

            chunks.append({
                "source": document["source"],
                "chunk": number,
                "text": part,
            })

    return chunks