from django.contrib import admin
from .models import CatalogProduct


@admin.register(CatalogProduct)
class CatalogProductAdmin(admin.ModelAdmin):
    list_display = ('sku', 'name', 'unit', 'group', 'created_at')
    search_fields = ('sku', 'name', 'group')
