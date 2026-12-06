# Источник: https://gist.github.com/borodicht/db02b38ff46b26a929727668673caeff (автор — borodicht)
# Изменения: добавлено понятное сообщение для пользователя pii_notice

import re

def main(requirements: str) -> dict:
    text = requirements or ""

    email_pattern = r'(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b'
    phone_pattern = r'(?:(?:\+|8)[\s\-()]*)?(?:\d[\s\-()]*){10,15}'
    password_pair_pattern = r'(?i)(password|passwd|pwd|пароль)\s*[:=]\s*\S+'
    password_word_pattern = r'(?i)\b(password|passwd|pwd|пароль)\b'

    found_email = re.search(email_pattern, text) is not None
    found_phone = re.search(phone_pattern, text) is not None
    found_password = (
        re.search(password_pair_pattern, text) is not None
        or re.search(password_word_pattern, text) is not None
    )

    masked = re.sub(email_pattern, "[EMAIL_MASKED]", text)
    masked = re.sub(phone_pattern, "[PHONE_MASKED]", masked)
    masked = re.sub(password_pair_pattern, "[PASSWORD_MASKED]", masked)

    has_sensitive = found_email or found_phone or found_password

    # НОВОЕ: список найденных типов данных
    found_types = []
    if found_email:
        found_types.append("email")
    if found_phone:
        found_types.append("телефон")
    if found_password:
        found_types.append("пароль")

    # НОВОЕ: понятное сообщение для пользователя
    if has_sensitive:
        pii_notice = ("🔒 В требованиях найдены и замаскированы персональные данные: "
                      + ", ".join(found_types)
                      + ". В модель они не передавались.")
    else:
        pii_notice = "✅ Персональные данные в требованиях не найдены."

    return {
        "has_sensitive": has_sensitive,
        "found_email": found_email,
        "found_phone": found_phone,
        "found_password": found_password,
        "masked_text": masked,
        "pii_notice": pii_notice
    }
