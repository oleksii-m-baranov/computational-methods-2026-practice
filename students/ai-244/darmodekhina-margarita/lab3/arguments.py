"""Класи аргументів інструментів."""
from pydantic import BaseModel, ConfigDict, Field


class SearchWorksArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str = Field(
        description=(
            "Тип роботи або категорія, одне-два слова українською, "
            "не все питання користувача цілком."
        )
    )


class MaterialInfoArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    material: str = Field(
        description=(
            "Назва матеріалу в нижньому регістрі, "
            "як вона записана в довіднику."
        )
    )


class CalcMaterialsArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    area: float = Field(gt=0, description="Площа в квадратних метрах (більше 0).")
    coverage_m2: float = Field(
        gt=0,
        description="Покриття однієї одиниці в м², отримане з довідника (більше 0).",
    )
    price: float = Field(
        ge=0,
        description="Ціна за одиницю в грн, отримана з довідника (не менше 0).",
    )


ARGS = {
    "search_works": SearchWorksArgs,
    "material_info": MaterialInfoArgs,
    "calc_materials": CalcMaterialsArgs,
}
