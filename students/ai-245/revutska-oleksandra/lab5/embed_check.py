"""Перевірка моделі ембедингів."""

import time

import numpy as np

import embedder


texts = [
    "Скільки коштує відправити посилку?",
    "Тариф на доставку",
    "Графік роботи кур'єрів",
]

started = time.time()

vectors = np.array(
    embedder.embed(texts),
    dtype="float32",
)

print(f"Час: {time.time() - started:.1f} с")
print(f"Довжина вектора: {vectors.shape[1]}")

print(
    f"Норма першого вектора: "
    f"{np.linalg.norm(vectors[0]):.3f}"
)

unit = vectors / np.linalg.norm(
    vectors,
    axis=1,
    keepdims=True,
)

print(
    f"Запит - 'Тариф на доставку': "
    f"{float(unit[0] @ unit[1]):.3f}"
)

print(
    f"Запит - 'Графік роботи кур'єрів': "
    f"{float(unit[0] @ unit[2]):.3f}"
)