from django.utils import timezone
from celery import shared_task

from common.utils import normalize_text, normalize_unit, parse_decimal
from imports_app.excel import count_data_rows, parse_mapped_rows
from .models import PriceList, PriceListItem


@shared_task(bind=True)
def parse_supplier_price_list(self, price_list_id: str) -> dict:
    price_list = PriceList.objects.select_related('supplier').get(id=price_list_id)
    try:
        if not price_list.mapping:
            raise ValueError('Не настроено соответствие колонок.')

        price_list.status = PriceList.Status.PARSING
        price_list.total_rows = count_data_rows(price_list.original_file.path, price_list.mapping)
        price_list.processed_rows = 0
        price_list.success_rows = 0
        price_list.error_rows = 0
        price_list.error_message = ''
        price_list.save(update_fields=['status', 'total_rows', 'processed_rows', 'success_rows', 'error_rows', 'error_message', 'updated_at'])

        for parsed in parse_mapped_rows(price_list.original_file.path, price_list.mapping):
            row_number = parsed['row_number']
            data = parsed['data']
            try:
                raw_name = str(data.get('name') or '').strip()
                supplier_sku = str(data.get('supplier_sku') or '').strip()
                if not raw_name and not supplier_sku:
                    continue
                PriceListItem.objects.update_or_create(
                    price_list=price_list,
                    row_number=row_number,
                    defaults={
                        'supplier': price_list.supplier,
                        'supplier_sku': supplier_sku,
                        'raw_name': raw_name or supplier_sku,
                        'normalized_name': normalize_text(raw_name or supplier_sku),
                        'unit': normalize_unit(data.get('unit') or ''),
                        'price': parse_decimal(data.get('price')),
                        'currency': str(data.get('currency') or price_list.supplier.currency or '').strip(),
                        'product_group': str(data.get('product_group') or '').strip(),
                        'raw_data': parsed['raw_data'],
                    }
                )
                price_list.success_rows += 1
            except Exception:
                price_list.error_rows += 1
            finally:
                price_list.processed_rows += 1
                if price_list.processed_rows % 50 == 0:
                    price_list.save(update_fields=['processed_rows', 'success_rows', 'error_rows', 'updated_at'])

        price_list.status = PriceList.Status.PARSED
        price_list.parsed_at = timezone.now()
        price_list.save(update_fields=['status', 'processed_rows', 'success_rows', 'error_rows', 'parsed_at', 'updated_at'])
        return {'status': price_list.status, 'processed_rows': price_list.processed_rows}
    except Exception as exc:
        price_list.status = PriceList.Status.FAILED
        price_list.error_message = str(exc)
        price_list.save(update_fields=['status', 'error_message', 'updated_at'])
        raise
