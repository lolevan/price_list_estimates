from rest_framework import serializers
from .models import Supplier, PriceList, PriceListItem


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = ['id', 'name', 'inn', 'currency', 'description', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class PriceListSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)

    class Meta:
        model = PriceList
        fields = [
            'id', 'supplier', 'supplier_name', 'original_file', 'original_filename', 'file_hash',
            'status', 'mapping', 'total_rows', 'processed_rows', 'success_rows', 'error_rows',
            'uploaded_by', 'uploaded_at', 'parsed_at', 'task_id', 'error_message', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'original_file', 'original_filename', 'file_hash', 'status', 'total_rows',
            'processed_rows', 'success_rows', 'error_rows', 'uploaded_by', 'uploaded_at',
            'parsed_at', 'task_id', 'error_message', 'created_at', 'updated_at'
        ]


class PriceListItemSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    catalog_product_name = serializers.CharField(source='catalog_product.name', read_only=True)
    catalog_product_sku = serializers.CharField(source='catalog_product.sku', read_only=True)

    class Meta:
        model = PriceListItem
        fields = [
            'id', 'price_list', 'supplier', 'supplier_name', 'supplier_sku', 'raw_name',
            'normalized_name', 'unit', 'price', 'currency', 'product_group', 'catalog_product',
            'catalog_product_name', 'catalog_product_sku', 'raw_data', 'row_number', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'normalized_name', 'created_at', 'updated_at']


class PriceListUploadSerializer(serializers.Serializer):
    file = serializers.FileField()

    def validate_file(self, value):
        name = value.name.lower()
        if not name.endswith('.xlsx'):
            raise serializers.ValidationError('Поддерживается только .xlsx. Формат .xls openpyxl не читает.')
        max_mb = self.context.get('max_upload_size_mb', 20)
        if value.size > max_mb * 1024 * 1024:
            raise serializers.ValidationError(f'Файл больше лимита {max_mb} MB.')
        return value


class ParseRequestSerializer(serializers.Serializer):
    mapping = serializers.JSONField()
