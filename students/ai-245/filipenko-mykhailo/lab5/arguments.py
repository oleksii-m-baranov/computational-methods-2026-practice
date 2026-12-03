from pydantic import BaseModel, Field, ConfigDict


class SearchLaptopsArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: str = Field(
        min_length=1,
        description=(
            "Одне або два слова українською, "
            "що точно відображають потребу користувача. "
            "Наприклад: навчання, програмування, "
            "ігри, дизайн, монтаж 8К. "
            "Не передавай повне питання користувача. "
            "Значення має бути рядком, а не списком."
        )
    )


class LaptopInfoArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model: str = Field(
        min_length=1,
        description=(
            "Точна назва однієї моделі, отримана "
            "через інструмент пошуку. "
            "Наприклад: StudyNova 14. "
            "Не передавай список моделей."
        )
    )


class CalcInstallmentArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    price: float = Field(
        gt=0,
        description=(
            "Точна ціна ноутбука у гривнях, "
            "отримана з результату laptop_info. "
            "Не використовуй вигадану ціну."
        )
    )

    months: int = Field(
        ge=1,
        le=60,
        description=(
            "Кількість місяців розстрочки "
            "із запиту користувача. "
            "Повинна бути більшою за нуль."
        )
    )

    overpay_percent: float = Field(
        ge=0,
        le=100,
        description=(
            "Відсоток переплати, зазначений "
            "користувачем. Наприклад, 10 для 10%."
        )
    )


class DocsArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: str = Field(
        min_length=3,
        max_length=300,
        description=(
            "Що знайти: одне-два речення українською, "
            "словами користувача"
        )
    )


ARGUMENT_MODELS = {
    "search_laptops": SearchLaptopsArgs,
    "laptop_info": LaptopInfoArgs,
    "calc_installment": CalcInstallmentArgs,
    "search_docs": DocsArgs
}