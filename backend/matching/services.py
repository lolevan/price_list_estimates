from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from rapidfuzz import fuzz, process

from catalog.models import CatalogProduct
from common.utils import normalize_text, normalize_unit
from estimates.models import EstimateItem
from .providers import get_ai_provider


@dataclass
class MatchDecision:
    product: CatalogProduct | None
    status: str
    source: str
    confidence: Decimal | None
    explanation: str = ''


class EstimateMatchingService:
    def match_item(self, item: EstimateItem) -> MatchDecision:
        exact_sku = self._match_exact_sku(item)
        if exact_sku:
            return exact_sku

        exact_name = self._match_exact_name(item)
        if exact_name:
            return exact_name

        candidates = self._get_fuzzy_candidates(item, limit=10)
        if candidates:
            best = candidates[0]
            confidence_float = best['score'] / 100
            confidence = Decimal(str(round(confidence_float, 4)))
            product = best['product']
            if confidence_float >= 0.85:
                return MatchDecision(product, EstimateItem.MatchStatus.AUTO_MATCHED, EstimateItem.MatchSource.FUZZY, confidence, 'Автоматическое fuzzy-сопоставление.')

        ai_decision = self._match_ai(item, candidates)
        if ai_decision:
            return ai_decision

        if candidates:
            best = candidates[0]
            confidence_float = best['score'] / 100
            confidence = Decimal(str(round(confidence_float, 4)))
            product = best['product'] if confidence_float >= 0.6 else None
            status = EstimateItem.MatchStatus.NEEDS_REVIEW if product else EstimateItem.MatchStatus.NOT_MATCHED
            return MatchDecision(product, status, EstimateItem.MatchSource.FUZZY, confidence, 'Низкая или средняя уверенность fuzzy-сопоставления.')

        return MatchDecision(None, EstimateItem.MatchStatus.NOT_MATCHED, EstimateItem.MatchSource.NONE, Decimal('0'), 'Кандидаты не найдены.')

    def _match_exact_sku(self, item: EstimateItem) -> MatchDecision | None:
        if not item.item_code:
            return None
        product = CatalogProduct.objects.filter(sku__iexact=item.item_code.strip()).first()
        if not product:
            return None
        return MatchDecision(product, EstimateItem.MatchStatus.AUTO_MATCHED, EstimateItem.MatchSource.EXACT_SKU, Decimal('1.0'), 'Точное совпадение по артикулу.')

    def _match_exact_name(self, item: EstimateItem) -> MatchDecision | None:
        normalized = item.normalized_name or normalize_text(item.raw_name)
        if not normalized:
            return None
        qs = CatalogProduct.objects.filter(normalized_name=normalized)
        if item.unit:
            unit = normalize_unit(item.unit)
            qs = qs.filter(unit=unit) | CatalogProduct.objects.filter(normalized_name=normalized, unit='')
        product = qs.first()
        if not product:
            return None
        return MatchDecision(product, EstimateItem.MatchStatus.AUTO_MATCHED, EstimateItem.MatchSource.EXACT_NAME, Decimal('0.9'), 'Точное совпадение по нормализованному названию.')

    def _get_fuzzy_candidates(self, item: EstimateItem, limit: int = 10) -> list[dict[str, Any]]:
        products = list(CatalogProduct.objects.all()[:5000])
        if not products:
            return []
        item_text = self._item_text(item)
        choices = {str(product.id): self._product_text(product) for product in products}
        extracted = process.extract(item_text, choices, scorer=fuzz.WRatio, limit=limit)
        products_by_id = {str(product.id): product for product in products}
        candidates = []
        for _, score, product_id in extracted:
            product = products_by_id[product_id]
            candidates.append({'product': product, 'score': score})
        return candidates

    def _match_ai(self, item: EstimateItem, candidates: list[dict[str, Any]]) -> MatchDecision | None:
        if not candidates:
            return None
        provider = get_ai_provider()
        item_payload = {
            'id': str(item.id),
            'item_code': item.item_code,
            'name': item.raw_name,
            'normalized_name': item.normalized_name,
            'unit': item.unit,
            'section': item.section,
        }
        candidate_payload = [
            {
                'id': str(candidate['product'].id),
                'sku': candidate['product'].sku,
                'name': candidate['product'].name,
                'unit': candidate['product'].unit,
                'group': candidate['product'].group,
                'fuzzy_score': round(candidate['score'] / 100, 4),
            }
            for candidate in candidates
        ]
        try:
            choice = provider.choose(item_payload, candidate_payload)
        except Exception as exc:
            best = candidates[0]
            return MatchDecision(
                best['product'] if best['score'] >= 60 else None,
                EstimateItem.MatchStatus.NEEDS_REVIEW,
                EstimateItem.MatchSource.FUZZY,
                Decimal(str(round(best['score'] / 100, 4))),
                f'AI provider failed: {exc}',
            )

        product = None
        if choice.product_id:
            product = CatalogProduct.objects.filter(id=choice.product_id).first()
        confidence = Decimal(str(round(float(choice.confidence), 4)))
        if choice.decision == 'match' and product and confidence >= Decimal('0.85'):
            status = EstimateItem.MatchStatus.AUTO_MATCHED
        elif choice.decision == 'needs_review' and product:
            status = EstimateItem.MatchStatus.NEEDS_REVIEW
        elif choice.decision == 'match' and product:
            status = EstimateItem.MatchStatus.NEEDS_REVIEW
        else:
            status = EstimateItem.MatchStatus.NO_MATCH if choice.decision == 'no_match' else EstimateItem.MatchStatus.NOT_MATCHED
            product = None
        return MatchDecision(product, status, EstimateItem.MatchSource.AI, confidence, choice.explanation)

    def apply_to_item(self, item: EstimateItem) -> EstimateItem:
        decision = self.match_item(item)
        item.catalog_product = decision.product
        item.match_status = decision.status
        item.match_source = decision.source
        item.match_confidence = decision.confidence
        item.match_explanation = decision.explanation
        item.save(update_fields=['catalog_product', 'match_status', 'match_source', 'match_confidence', 'match_explanation', 'normalized_name', 'unit', 'updated_at'])
        return item

    def _item_text(self, item: EstimateItem) -> str:
        return f'{item.item_code} {item.raw_name} {item.unit} {item.section}'.strip()

    def _product_text(self, product: CatalogProduct) -> str:
        return f'{product.sku} {product.name} {product.unit} {product.group}'.strip()
