from django.contrib import admin
from .models import Supplier, PriceList, PriceListItem


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('name', 'inn', 'currency', 'created_at')
    search_fields = ('name', 'inn')


@admin.register(PriceList)
class PriceListAdmin(admin.ModelAdmin):
    list_display = ('original_filename', 'supplier', 'status', 'processed_rows', 'success_rows', 'error_rows', 'uploaded_at')
    list_filter = ('status', 'supplier')
    search_fields = ('original_filename', 'supplier__name')


@admin.register(PriceListItem)
class PriceListItemAdmin(admin.ModelAdmin):
    list_display = ('row_number', 'supplier_sku', 'raw_name', 'supplier', 'price', 'currency', 'catalog_product')
    search_fields = ('supplier_sku', 'raw_name')
    list_filter = ('supplier', 'currency')
