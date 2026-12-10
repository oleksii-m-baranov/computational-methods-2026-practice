SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "search_works",
            "description": (
                "Шукає ремонтні роботи за назвою, категорією або приміщенням. "
                "Використовуй, коли користувач описує, що хоче зробити в квартирі."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": (
                            "Тип роботи або категорія, одне-два слова українською, "
                            "не все питання користувача цілком."
                        ),
                    }
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "material_info",
            "description": (
                "Шукає матеріал у довіднику за назвою та повертає одиницю продажу, "
                "ціну й покриття на одиницю в м². Використовуй, коли назва матеріалу вже відома."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "material": {
                        "type": "string",
                        "description": (
                            "Назва матеріалу в нижньому регістрі, "
                            "як вона записана в довіднику."
                        ),
                    }
                },
                "required": ["material"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calc_materials",
            "description": (
                "Обчислює, скільки одиниць матеріалу потрібно на площу, та загальну вартість. "
                "Використовуй завжди, коли треба порахувати кількість або вартість; "
                "самостійно модель не рахує."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "area": {
                        "type": "number",
                        "description": "Площа в квадратних метрах.",
                    },
                    "coverage_m2": {
                        "type": "number",
                        "description": "Покриття однієї одиниці, отримане з довідника.",
                    },
                    "price": {
                        "type": "number",
                        "description": "Ціна за одиницю, отримана з довідника.",
                    },
                },
                "required": ["area", "coverage_m2", "price"],
            },
        },
    },
]
