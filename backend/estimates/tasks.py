from django.utils import timezone
from celery import shared_task

from common.utils import normalize_text, normalize_unit, parse_decimal
from imports_app.excel import count_data_rows, parse_mapped_rows
from matching.services import EstimateMatchingService
from .models import Estimate, EstimateItem


@shared_task(bind=True)
def parse_estimate(self, estimate_id: str) -> dict:
    estimate = Estimate.objects.select_related('project').get(id=estimate_id)
    try:
        if not estimate.mapping:
            raise ValueError('Не настроено соответствие колонок.')

        estimate.status = Estimate.Status.PARSING
        estimate.total_rows = count_data_rows(estimate.original_file.path, estimate.mapping)
        estimate.processed_rows = 0
        estimate.success_rows = 0
        estimate.error_rows = 0
        estimate.error_message = ''
        estimate.save(update_fields=['status', 'total_rows', 'processed_rows', 'success_rows', 'error_rows', 'error_message', 'updated_at'])

        for parsed in parse_mapped_rows(estimate.original_file.path, estimate.mapping):
            row_number = parsed['row_number']
            data = parsed['data']
            try:
                raw_name = str(data.get('name') or '').strip()
                item_code = str(data.get('item_code') or '').strip()
                if not raw_name and not item_code:
                    continue
                EstimateItem.objects.update_or_create(
                    estimate=estimate,
                    row_number=row_number,
                    defaults={
                        'item_code': item_code,
                        'raw_name': raw_name or item_code,
                        'normalized_name': normalize_text(raw_name or item_code),
                        'unit': normalize_unit(data.get('unit') or ''),
                        'quantity': parse_decimal(data.get('quantity')),
                        'material_price': parse_decimal(data.get('material_price')),
                        'installation_price': parse_decimal(data.get('installation_price')),
                        'total_price': parse_decimal(data.get('total_price')),
                        'section': str(data.get('section') or '').strip(),
                        'raw_data': parsed['raw_data'],
                    }
                )
                estimate.success_rows += 1
            except Exception:
                estimate.error_rows += 1
            finally:
                estimate.processed_rows += 1
                if estimate.processed_rows % 50 == 0:
                    estimate.save(update_fields=['processed_rows', 'success_rows', 'error_rows', 'updated_at'])

        estimate.status = Estimate.Status.PARSED
        estimate.parsed_at = timezone.now()
        estimate.save(update_fields=['status', 'processed_rows', 'success_rows', 'error_rows', 'parsed_at', 'updated_at'])
        return {'status': estimate.status, 'processed_rows': estimate.processed_rows}
    except Exception as exc:
        estimate.status = Estimate.Status.FAILED
        estimate.error_message = str(exc)
        estimate.save(update_fields=['status', 'error_message', 'updated_at'])
        raise


@shared_task(bind=True)
def match_estimate_items(self, estimate_id: str) -> dict:
    estimate = Estimate.objects.get(id=estimate_id)
    service = EstimateMatchingService()
    try:
        estimate.status = Estimate.Status.MATCHING
        estimate.error_message = ''
        estimate.processed_rows = 0
        estimate.total_rows = estimate.items.count()
        estimate.save(update_fields=['status', 'error_message', 'processed_rows', 'total_rows', 'updated_at'])

        for item in estimate.items.exclude(match_status=EstimateItem.MatchStatus.NO_MATCH).iterator():
            service.apply_to_item(item)
            estimate.processed_rows += 1
            if estimate.processed_rows % 25 == 0:
                estimate.save(update_fields=['processed_rows', 'updated_at'])

        estimate.status = Estimate.Status.MATCHED
        estimate.save(update_fields=['status', 'processed_rows', 'updated_at'])
        return {'status': estimate.status, 'processed_rows': estimate.processed_rows}
    except Exception as exc:
        estimate.status = Estimate.Status.FAILED
        estimate.error_message = str(exc)
        estimate.save(update_fields=['status', 'error_message', 'updated_at'])
        raise
