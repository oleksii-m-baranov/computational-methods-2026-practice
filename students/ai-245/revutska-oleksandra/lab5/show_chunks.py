
"""Перегляд нарізання одного документа для лабораторної №5."""

import argparse
from pathlib import Path

import chunking


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path")
    parser.add_argument("method", choices=["fixed", "paragraphs"])
    parser.add_argument("size", type=int)
    parser.add_argument("overlap", type=int, nargs="?", default=0)
    args = parser.parse_args()

    text = Path(args.path).read_text(encoding="utf-8-sig").strip()

    if args.method == "fixed":
        parts = chunking.split_fixed(
            text, args.size, args.overlap
        )
    else:
        parts = chunking.split_paragraphs(text, args.size)

    cut = 0

    print(f"Документ: {args.path}")
    print(f"Метод: {args.method}")
    print(f"Розмір: {args.size}")
    print(f"Перекриття: {args.overlap}")

    for number, part in enumerate(parts, 1):
        ends_ok = part.rstrip().endswith(
            (".", "!", "?", "…", ":")
        )

        if not ends_ok:
            cut += 1

        marker = (
            "" if ends_ok
            else " [закінчується посеред речення]"
        )

        print(f"\n--- Чанк {number}, {len(part)} символів{marker}")
        print(part)

    print("\n" + "=" * 50)
    print(f"Усього чанків: {len(parts)}")
    print(f"Закінчуються посеред речення: {cut}")
    print(f"Максимальна довжина: {max(map(len, parts), default=0)}")
    print("=" * 50)


if __name__ == "__main__":
    main()
