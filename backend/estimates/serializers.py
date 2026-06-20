from rest_framework import serializers
from .models import Estimate, EstimateItem


class EstimateSerializer(serializers.ModelSerializer):
    project_name = serializers.CharField(source='project.name', read_only=True)

    class Meta:
        model = Estimate
        fields = [
            'id', 'project', 'project_name', 'name', 'original_file', 'original_filename', 'file_hash',
            'status', 'mapping', 'total_rows', 'processed_rows', 'success_rows', 'error_rows',
            'uploaded_by', 'uploaded_at', 'parsed_at', 'task_id', 'error_message', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'original_file', 'original_filename', 'file_hash', 'status', 'total_rows',
            'processed_rows', 'success_rows', 'error_rows', 'uploaded_by', 'uploaded_at',
            'parsed_at', 'task_id', 'error_message', 'created_at', 'updated_at'
        ]


class EstimateItemSerializer(serializers.ModelSerializer):
    catalog_product_name = serializers.CharField(source='catalog_product.name', read_only=True)
    catalog_product_sku = serializers.CharField(source='catalog_product.sku', read_only=True)

    class Meta:
        model = EstimateItem
        fields = [
            'id', 'estimate', 'row_number', 'item_code', 'raw_name', 'normalized_name', 'unit',
            'quantity', 'material_price', 'installation_price', 'total_price', 'section',
            'catalog_product', 'catalog_product_name', 'catalog_product_sku', 'match_status',
            'match_confidence', 'match_source', 'match_explanation', 'no_match_reason',
            'raw_data', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'normalized_name', 'created_at', 'updated_at']


class EstimateUploadSerializer(serializers.Serializer):
    file = serializers.FileField()
    name = serializers.CharField(required=False, allow_blank=True)

    def validate_file(self, value):
        name = value.name.lower()
        if not name.endswith('.xlsx'):
            raise serializers.ValidationError('Поддерживается только .xlsx. Формат .xls openpyxl не читает.')
        max_mb = self.context.get('max_upload_size_mb', 20)
        if value.size > max_mb * 1024 * 1024:
            raise serializers.ValidationError(f'Файл больше лимита {max_mb} MB.')
        return value


class EstimateParseRequestSerializer(serializers.Serializer):
    mapping = serializers.JSONField()


class ManualMatchSerializer(serializers.Serializer):
    catalog_product = serializers.UUIDField()


class MarkNoMatchSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_blank=True)
