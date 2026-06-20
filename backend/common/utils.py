import re
import hashlib
from decimal import Decimal, InvalidOperation
from typing import Any


SPACE_RE = re.compile(r'\s+')
NON_TEXT_RE = re.compile(r'[^\w\sа-яА-ЯёЁ.,+\-/]')


def normalize_text(value: Any) -> str:
    if value is None:
        return ''
    text = str(value).strip().lower()
    text = text.replace('ё', 'е')
    text = NON_TEXT_RE.sub(' ', text)
    text = SPACE_RE.sub(' ', text)
    return text.strip()


def normalize_unit(value: Any) -> str:
    text = normalize_text(value)
    mapping = {
        'шт.': 'шт',
        'штука': 'шт',
        'штуки': 'шт',
        'ед': 'шт',
        'м.': 'м',
        'метр': 'м',
        'метры': 'м',
        'м2': 'м2',
        'м²': 'м2',
        'кг.': 'кг',
    }
    return mapping.get(text, text)


def parse_decimal(value: Any) -> Decimal | None:
    if value is None or value == '':
        return None
    if isinstance(value, Decimal):
        return value
    if isinstance(value, (int, float)):
        return Decimal(str(value))

    text = str(value).strip()
    if not text:
        return None
    text = text.replace('\xa0', '').replace(' ', '')
    text = text.replace('₽', '').replace('$', '').replace('€', '').replace('¥', '')
    text = text.replace(',', '.')
    cleaned = re.sub(r'[^0-9.\-]', '', text)
    if cleaned in {'', '-', '.', '-.'}:
        return None
    try:
        return Decimal(cleaned)
    except InvalidOperation:
        return None


def file_sha256(uploaded_file) -> str:
    hasher = hashlib.sha256()
    pos = uploaded_file.tell() if hasattr(uploaded_file, 'tell') else None
    for chunk in uploaded_file.chunks():
        hasher.update(chunk)
    if pos is not None and hasattr(uploaded_file, 'seek'):
        uploaded_file.seek(pos)
    return hasher.hexdigest()
