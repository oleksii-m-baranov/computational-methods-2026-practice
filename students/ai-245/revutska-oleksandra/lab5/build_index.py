
"""Будує індекс за параметрами config.py."""

import config
import rag


def main():
    print("Побудова FAISS-індексу...")
    print("Створення ембедингів або читання кешу...")

    index = rag.build_from_config()
    index.save()

    lengths = [
        len(chunk["text"])
        for chunk in index.chunks
    ]

    print(f"Чанків: {len(index.chunks)}")

    print(
        f"Середня довжина: "
        f"{sum(lengths) / len(lengths):.0f} символів"
    )

    print(f"Найкоротший чанк: {min(lengths)}")
    print(f"Найдовший чанк: {max(lengths)}")

    print(f"Модель ембедингів: {config.EMBED_MODEL}")
    print(f"Довжина вектора: {index.faiss.d}")
    print(f"Записів в індексі: {index.faiss.ntotal}")

    print(f"Індекс збережено в: {config.INDEX_DIR}")


if __name__ == "__main__":
    main()