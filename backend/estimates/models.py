from django.conf import settings
from django.db import models
from common.models import UUIDBaseModel
from common.utils import normalize_text, normalize_unit


class Estimate(UUIDBaseModel):
    class Status(models.TextChoices):
        UPLOADED = 'uploaded', 'Uploaded'
        PREVIEWED = 'previewed', 'Previewed'
        PARSING = 'parsing', 'Parsing'
        PARSED = 'parsed', 'Parsed'
        MATCHING = 'matching', 'Matching'
        MATCHED = 'matched', 'Matched'
        FAILED = 'failed', 'Failed'

    project = models.ForeignKey('projects.Project', on_delete=models.CASCADE, related_name='estimates')
    name = models.CharField(max_length=255)
    original_file = models.FileField(upload_to='estimates/%Y/%m/%d/')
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
        indexes = [models.Index(fields=['project', 'status']), models.Index(fields=['file_hash'])]

    def __str__(self):
        return self.name


class EstimateItem(UUIDBaseModel):
    class MatchStatus(models.TextChoices):
        NOT_MATCHED = 'not_matched', 'Not matched'
        AUTO_MATCHED = 'auto_matched', 'Auto matched'
        MANUALLY_MATCHED = 'manually_matched', 'Manually matched'
        NO_MATCH = 'no_match', 'No match'
        NEEDS_REVIEW = 'needs_review', 'Needs review'

    class MatchSource(models.TextChoices):
        EXACT_SKU = 'exact_sku', 'Exact SKU'
        EXACT_NAME = 'exact_name', 'Exact name'
        FUZZY = 'fuzzy', 'Fuzzy'
        AI = 'ai', 'AI'
        MANUAL = 'manual', 'Manual'
        NONE = 'none', 'None'

    estimate = models.ForeignKey(Estimate, on_delete=models.CASCADE, related_name='items')
    row_number = models.PositiveIntegerField()
    item_code = models.CharField(max_length=255, blank=True)
    raw_name = models.CharField(max_length=1024)
    normalized_name = models.CharField(max_length=1024, db_index=True, blank=True)
    unit = models.CharField(max_length=64, blank=True)
    quantity = models.DecimalField(max_digits=16, decimal_places=4, null=True, blank=True)
    material_price = models.DecimalField(max_digits=16, decimal_places=4, null=True, blank=True)
    installation_price = models.DecimalField(max_digits=16, decimal_places=4, null=True, blank=True)
    total_price = models.DecimalField(max_digits=16, decimal_places=4, null=True, blank=True)
    section = models.CharField(max_length=255, blank=True)
    catalog_product = models.ForeignKey(
        'catalog.CatalogProduct',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='estimate_items',
    )
    match_status = models.CharField(max_length=32, choices=MatchStatus.choices, default=MatchStatus.NOT_MATCHED)
    match_confidence = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True)
    match_source = models.CharField(max_length=32, choices=MatchSource.choices, default=MatchSource.NONE)
    match_explanation = models.TextField(blank=True)
    no_match_reason = models.TextField(blank=True)
    raw_data = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['row_number']
        unique_together = [('estimate', 'row_number')]
        indexes = [
            models.Index(fields=['estimate', 'match_status']),
            models.Index(fields=['item_code']),
            models.Index(fields=['normalized_name']),
            models.Index(fields=['catalog_product']),
        ]

    def save(self, *args, **kwargs):
        self.normalized_name = normalize_text(self.raw_name)
        self.unit = normalize_unit(self.unit)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.raw_name
