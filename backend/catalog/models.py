from django.db import models
from common.models import UUIDBaseModel
from common.utils import normalize_text, normalize_unit


class CatalogProduct(UUIDBaseModel):
    sku = models.CharField(max_length=128, unique=True)
    name = models.CharField(max_length=512)
    normalized_name = models.CharField(max_length=512, db_index=True, blank=True)
    unit = models.CharField(max_length=64, blank=True)
    group = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['sku']),
            models.Index(fields=['normalized_name']),
            models.Index(fields=['group']),
        ]

    def save(self, *args, **kwargs):
        self.normalized_name = normalize_text(self.name)
        self.unit = normalize_unit(self.unit)
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.sku} — {self.name}'
