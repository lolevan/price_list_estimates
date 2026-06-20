from decimal import Decimal
from common.utils import normalize_text, parse_decimal


def test_normalize_text():
    assert normalize_text('  Кабель   ВВГнг-LS  ') == 'кабель ввгнг-ls'


def test_parse_decimal_russian_number():
    assert parse_decimal('1 200,50 ₽') == Decimal('1200.50')
