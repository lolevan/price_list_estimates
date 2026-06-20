from django.contrib import admin
from .models import Estimate, EstimateItem


@admin.register(Estimate)
class EstimateAdmin(admin.ModelAdmin):
    list_display = ('name', 'project', 'status', 'processed_rows', 'success_rows', 'error_rows', 'uploaded_at')
    list_filter = ('status', 'project')
    search_fields = ('name', 'original_filename', 'project__name')


@admin.register(EstimateItem)
class EstimateItemAdmin(admin.ModelAdmin):
    list_display = ('row_number', 'item_code', 'raw_name', 'estimate', 'catalog_product', 'match_status', 'match_confidence')
    search_fields = ('item_code', 'raw_name', 'catalog_product__name')
    list_filter = ('match_status', 'match_source')
