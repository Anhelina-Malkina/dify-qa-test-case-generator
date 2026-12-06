import json


def main(llm_output: str) -> dict:
    required = {
        "id": str,
        "title": str,
        "preconditions": list,
        "steps": list,
        "expected_result": str,
        "priority": str,
    }

    text = (llm_output or "").strip()

    # Убираем обёртку ```json ... ```, если модель её добавила
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else ""
        if text.rstrip().endswith("```"):
            text = text.rstrip()[:-3]
        text = text.strip()

    errors = []
    test_cases = []

    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        data = None
        errors.append(f"Невалидный JSON: {e.msg} (строка {e.lineno}, столбец {e.colno})")

    if data is not None:
        if not isinstance(data, dict) or "test_cases" not in data:
            errors.append('Нет ключа "test_cases" на верхнем уровне')
        elif not isinstance(data["test_cases"], list) or len(data["test_cases"]) == 0:
            errors.append('"test_cases" должен быть непустым массивом')
        else:
            test_cases = data["test_cases"]
            for i, tc in enumerate(test_cases, start=1):
                if not isinstance(tc, dict):
                    errors.append(f"Тест-кейс №{i}: не является объектом")
                    continue
                for field, field_type in required.items():
                    if field not in tc:
                        errors.append(f"Тест-кейс №{i}: нет поля \"{field}\"")
                    elif not isinstance(tc[field], field_type):
                        type_name = "массив" if field_type is list else "строка"
                        errors.append(f"Тест-кейс №{i}: поле \"{field}\" должно быть типа {type_name}")

    is_valid = len(errors) == 0

    return {
        "is_valid": is_valid,
        "error_message": "\n".join(errors),
        "test_cases_count": len(test_cases) if is_valid else 0,
        "test_cases": test_cases if is_valid else [],
    }
