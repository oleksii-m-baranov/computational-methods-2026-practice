"""Перевірка моделі ембедингів: довжина вектора, норма, близькість трьох текстів."""
import time

import numpy as np

import embedder

texts = [
    "Коли проходить заняття з йоги?",
    "Розклад занять у залі",
    "Інструкція з використання гантелей"]
started = time.time()
vectors = np.array(embedder.embed(texts), dtype="float32")
print(f"Час: {time.time() - started:.1f} с (з кешем буде майже 0)")
print(f"Довжина вектора: {vectors.shape[1]}")
print(f"Довжина (норма) першого вектора: {np.linalg.norm(vectors[0]):.3f}  (1.000 - вектори вже нормалізовані)")

unit = vectors / np.linalg.norm(vectors, axis=1, keepdims=True)
print(f"Запит - 'Розклад занять у залі'      : {float(unit[0] @ unit[1]):.3f}")
print(f"Запит - 'Інструкція з використання гантелей' : {float(unit[0] @ unit[2]):.3f}")
