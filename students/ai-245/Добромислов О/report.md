# Лабораторна робота № 3. Обробка помилок інструментів і трасування агента

**Виконав:** Добромислов О.М.  
**Група:** АІ-245  
**Варіант:** 3  
**Предметна область:** Доставка посилок

---

## 1. Мета роботи

Реалізувати багаторівневу перевірку викликів інструментів (`name`, `permission`, `syntax`, `schema`, `meaning`, `tool`), генерацію схем через класи **Pydantic**, обмеження серійних помилок моделі (`MAX_RETRIES`, `check_response`) та трасування в **Langfuse** для предметної області **«Доставка посилок»** (Варіант 3).

---

## 2. Класи аргументів інструментів (`arguments.py`)

Для трьох дозволених інструментів (`search_rules`, `tariff_info`, `calc_price`) описано моделі Pydantic із забороною зайвих полів (`ConfigDict(extra="forbid")`), обмеженнями довжини рядків та числовими межами:

```python
from pydantic import BaseModel, ConfigDict, Field


class SearchRulesArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str = Field(
        min_length=1,
        max_length=80,
        description="Тип вантажу або обмеження (1-2 слова українською, не все питання цілком)",
    )


class TariffInfoArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    city: str = Field(
        min_length=1,
        max_length=60,
        description="Назва міста українською в називному відмінку",
    )


class CalcPriceArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    weight: float = Field(
        gt=0,
        le=100,
        description="Вага посилки в кілограмах (додатне число)",
    )
    price_per_kg: float = Field(
        gt=0,
        le=10000,
        description="Ціна за кілограм у гривнях з довідника тарифів",
    )
    min_price: float = Field(
        ge=0,
        le=100000,
        description="Мінімальна вартість відправлення в гривнях з довідника тарифів",
    )


ARGS = {
    "search_rules": SearchRulesArgs,
    "tariff_info": TariffInfoArgs,
    "calc_price": CalcPriceArgs,
}
