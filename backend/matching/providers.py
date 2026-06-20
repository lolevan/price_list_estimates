import json
from dataclasses import dataclass
from typing import Any

import requests
from django.conf import settings
from rapidfuzz import fuzz


@dataclass
class AIChoice:
    product_id: str | None
    confidence: float
    decision: str
    explanation: str


class BaseAIProvider:
    def choose(self, item: dict[str, Any], candidates: list[dict[str, Any]]) -> AIChoice:
        raise NotImplementedError


class MockAIProvider(BaseAIProvider):
    def choose(self, item: dict[str, Any], candidates: list[dict[str, Any]]) -> AIChoice:
        if not candidates:
            return AIChoice(None, 0.0, 'no_match', 'Нет кандидатов для сопоставления.')
        text = f"{item.get('item_code', '')} {item.get('name', '')} {item.get('unit', '')}".strip()
        best = None
        best_score = 0
        for candidate in candidates:
            candidate_text = f"{candidate.get('sku', '')} {candidate.get('name', '')} {candidate.get('unit', '')}".strip()
            score = fuzz.WRatio(text, candidate_text)
            if score > best_score:
                best = candidate
                best_score = score
        confidence = round(best_score / 100, 4)
        if confidence >= 0.85:
            decision = 'match'
        elif confidence >= 0.6:
            decision = 'needs_review'
        else:
            decision = 'no_match'
        return AIChoice(
            product_id=str(best['id']) if best and decision != 'no_match' else None,
            confidence=confidence,
            decision=decision,
            explanation=f'Mock AI выбрал кандидата по текстовой похожести: {confidence:.2f}',
        )


class OpenAICompatibleProvider(BaseAIProvider):
    def choose(self, item: dict[str, Any], candidates: list[dict[str, Any]]) -> AIChoice:
        if not settings.AI_API_KEY:
            return MockAIProvider().choose(item, candidates)

        prompt = {
            'task': 'Выбери наиболее подходящий товар каталога для позиции сметы.',
            'rules': [
                'Выбирай только из candidates.',
                'Если подходящего товара нет, верни decision=no_match.',
                'confidence должен быть от 0 до 1.',
                'Ответ должен быть JSON без markdown.'
            ],
            'item': item,
            'candidates': candidates,
            'response_schema': {
                'product_id': 'uuid или null',
                'confidence': 'float 0..1',
                'decision': 'match | no_match | needs_review',
                'explanation': 'short russian explanation'
            }
        }

        url = settings.AI_BASE_URL.rstrip('/') + '/chat/completions'
        response = requests.post(
            url,
            headers={
                'Authorization': f'Bearer {settings.AI_API_KEY}',
                'Content-Type': 'application/json',
            },
            json={
                'model': settings.AI_MODEL,
                'messages': [
                    {'role': 'system', 'content': 'Ты сервис сопоставления товарных позиций. Отвечай только JSON.'},
                    {'role': 'user', 'content': json.dumps(prompt, ensure_ascii=False)},
                ],
                'temperature': 0,
            },
            timeout=30,
        )
        response.raise_for_status()
        content = response.json()['choices'][0]['message']['content']
        data = json.loads(content)
        return AIChoice(
            product_id=data.get('product_id'),
            confidence=float(data.get('confidence') or 0),
            decision=data.get('decision') or 'needs_review',
            explanation=data.get('explanation') or '',
        )


def get_ai_provider() -> BaseAIProvider:
    if settings.AI_PROVIDER.lower() in {'openai', 'openai-compatible', 'compatible'}:
        return OpenAICompatibleProvider()
    return MockAIProvider()
