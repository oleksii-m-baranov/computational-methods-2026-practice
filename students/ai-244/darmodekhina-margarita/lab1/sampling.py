from providers import make_client
from utils.lab_logger import custom_logger

logger = custom_logger("lab1")

client, model = make_client("local_qwen")
client = client.with_options(timeout=300.0)
CREATIVE = "Запропонуй назву екологічного стартапу з переробки відходів."
FACTUAL = "У якому році було ухвалено Паризьку кліматичну угоду? Відповідай лише роком."


def run(prompt: str, n: int = 3, **params) -> list[str]:
    """Запускає промпт n разів і повертає список відповідей."""
    answers = []
    for i in range(n):
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                **params,
            )
            content = resp.choices[0].message.content or ""
            answers.append(content.strip())
        except Exception as exc:
            logger.warning(f"Спроба {i + 1} завершилась помилкою: {exc}")
            answers.append(f"[TIMEOUT/ERROR: {exc}]")
    return answers


def main():
    for t in [0.0, 0.7, 1.5]:
        answers = run(CREATIVE, n=3, temperature=t)
        valid = [a for a in answers if not a.startswith("[TIMEOUT/ERROR")]
        logger.info(f"temperature={t}: унікальних {len(set(valid))} з {len(valid)}")
        for a in answers:
            logger.info(f"  {a}")

    for p in [0.1, 0.5, 1.0]:
        answers = run(CREATIVE, n=3, temperature=0.7, top_p=p)
        valid = [a for a in answers if not a.startswith("[TIMEOUT/ERROR")]
        logger.info(f"top_p={p}: унікальних {len(set(valid))} з {len(valid)}")
        for a in answers:
            logger.info(f"  {a}")

    answers = run(FACTUAL, n=3, temperature=0.2)
    valid = [a for a in answers if not a.startswith("[TIMEOUT/ERROR")]
    logger.info(f"FACTUAL (temp=0.2): унікальних {len(set(valid))} з {len(valid)}")
    for a in answers:
        logger.info(f"  {a}")


if __name__ == "__main__":
    main()
