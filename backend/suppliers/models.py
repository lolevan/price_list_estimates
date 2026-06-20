from django.conf import settings
from django.db import models
from common.models import UUIDBaseModel
from common.utils import normalize_text, normalize_unit


class Supplier(UUIDBaseModel):
    class Currency(models.TextChoices):
        RUB = 'RUB', 'RUB'
        USD = 'USD', 'USD'
        EUR = 'EUR', 'EUR'
        CNY = 'CNY', 'CNY'

    name = models.CharField(max_length=255)
    inn = models.CharField(max_length=32, blank=True, null=True, unique=True)
    currency = models.CharField(max_length=8, choices=Currency.choices, default=Currency.RUB)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']
        indexes = [models.Index(fields=['name']), models.Index(fields=['inn'])]

    def __str__(self):
        return self.name


class PriceList(UUIDBaseModel):
    class Status(models.TextChoices):
        UPLOADED = 'uploaded', 'Uploaded'
        PREVIEWED = 'previewed', 'Previewed'
        PARSING = 'parsing', 'Parsing'
        PARSED = 'parsed', 'Parsed'
        FAILED = 'failed', 'Failed'
        CANCELLED = 'cancelled', 'Cancelled'

    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='price_lists')
    original_file = models.FileField(upload_to='price_lists/%Y/%m/%d/')
    original_filename = models.CharField(max_length=255)
    file_hash = models.CharField(max_length=64, blank=True, db_index=True)
    status = models.CharField(max_length=32, choices=Status.choices, default=Status.UPLOADED)
    mapping = models.JSONField(blank=True, null=True)
    total_rows = models.PositiveIntegerField(default=0)
    processed_rows = models.PositiveIntegerField(default=0)
    success_rows = models.PositiveIntegerField(default=0)
    error_rows = models.PositiveIntegerField(default=0)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    parsed_at = models.DateTimeField(null=True, blank=True)
    task_id = models.CharField(max_length=255, blank=True)
    error_message = models.TextField(blank=True)

    class Meta:
        ordering = ['-uploaded_at']
        indexes = [models.Index(fields=['supplier', 'status']), models.Index(fields=['file_hash'])]

    def __str__(self):
        return f'{self.supplier.name}: {self.original_filename}'


class PriceListItem(UUIDBaseModel):
    price_list = models.ForeignKey(PriceList, on_delete=models.CASCADE, related_name='items')
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='price_items')
    supplier_sku = models.CharField(max_length=255, blank=True)
    raw_name = models.CharField(max_length=1024)
    normalized_name = models.CharField(max_length=1024, db_index=True, blank=True)
    unit = models.CharField(max_length=64, blank=True)
    price = models.DecimalField(max_digits=16, decimal_places=4, null=True, blank=True)
    currency = models.CharField(max_length=8, blank=True)
    product_group = models.CharField(max_length=255, blank=True)
    catalog_product = models.ForeignKey(
        'catalog.CatalogProduct',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='supplier_price_items',
    )
    raw_data = models.JSONField(default=dict, blank=True)
    row_number = models.PositiveIntegerField()

    class Meta:
        ordering = ['row_number']
        unique_together = [('price_list', 'row_number')]
        indexes = [
            models.Index(fields=['supplier', 'supplier_sku']),
            models.Index(fields=['normalized_name']),
            models.Index(fields=['catalog_product']),
        ]

    def save(self, *args, **kwargs):
        self.normalized_name = normalize_text(self.raw_name)
        self.unit = normalize_unit(self.unit)
        if not self.currency:
            self.currency = self.supplier.currency
        super().save(*args, **kwargs)

    def __str__(self):
        return self.raw_name
