"""Класи аргументів інструментів для Варіанта 7 (Подорожі)."""

from pydantic import BaseModel, ConfigDict, Field

class RouteSearchArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str = Field(
        min_length=1,
        description=(
            "Тип відпочинку або назва місця, одне-два слова українською "
            "(наприклад: 'історія', 'гори', 'Кам'янець-Подільський'). "
            "Не передавай усе питання користувача і ніколи не передавай null."
        ),
    )


class TransportInfoArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    route: str = Field(
        min_length=1,
        description=(
            "Обов'язковий єдиний ключ 'route': точна назва маршруту з довідника "
            "(наприклад: 'Кам'янець-Подільський', 'Яремче', 'Львів Гастрономічний'). "
            "Передавай лише {'route': '...'}; НІКОЛИ не використовуй 'from' або 'to'."
        ),
    )


class CalcBudgetArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    price_per_person: float = Field(
        gt=0,
        description=(
            "Вартість проїзду на одну особу — обов'язкове додатне число (> 0), "
            "яке вже повернув transport_info. НІКОЛИ не передавай null і не викликай "
            "calc_budget, поки не отримав ціну з transport_info."
        ),
    )
    people: int = Field(
        gt=0,
        description=(
            "Кількість людей у групі — обов'язкове ціле число (>= 1, наприклад: 2, 3, 4, 5). "
            "НІКОЛИ не передавай null."
        ),
    )
    extra: float = Field(
        ge=0,
        description=(
            "Додаткові витрати на всю групу — обов'язкове число (>= 0; "
            "якщо додаткових витрат немає, передавай 0). НІКОЛИ не передавай null."
        ),
    )


ARGS = {
    "search_routes": RouteSearchArgs,
    "transport_info": TransportInfoArgs,
    "calc_budget": CalcBudgetArgs,
}