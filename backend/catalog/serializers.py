from rest_framework import serializers
from .models import CatalogProduct


class CatalogProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = CatalogProduct
        fields = [
            'id', 'sku', 'name', 'normalized_name', 'unit', 'group',
            'description', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'normalized_name', 'created_at', 'updated_at']
