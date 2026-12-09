"""Класи аргументів інструментів."""
from pydantic import BaseModel, ConfigDict, Field


class SearchRoutesArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str = Field(
        min_length=1,
        description="Тип відпочинку або назва місця, одне-два слова українською (наприклад: 'історія', 'гори', 'море'), не все питання користувача."
    )


class TransportInfoArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    route: str = Field(
        min_length=1,
        description="Точна назва маршруту, як вона записана в довіднику (наприклад: 'Кам'янець-Подільський')."
    )


class CalcBudgetArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    price_per_person: float = Field(
        gt=0,
        le=50000,
        description="Вартість проїзду на одну особу в гривнях (має бути більшою за 0, дізнайся її через transport_info)."
    )
    people: int = Field(
        ge=1,
        le=100,
        description="Кількість людей у групі (ціле число від 1)."
    )
    extra: float = Field(
        default=0,
        ge=0,
        le=500000,
        description="Додаткові витрати на всю групу в гривнях; якщо їх немає, передавай 0."
    )


ARGS = {
    "search_routes": SearchRoutesArgs,
    "transport_info": TransportInfoArgs,
    "calc_budget": CalcBudgetArgs,
}