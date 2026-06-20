from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from suppliers.serializers import PriceListItemSerializer
from .models import CatalogProduct
from .serializers import CatalogProductSerializer


class CatalogProductViewSet(viewsets.ModelViewSet):
    queryset = CatalogProduct.objects.all()
    serializer_class = CatalogProductSerializer
    search_fields = ['sku', 'name', 'group']
    ordering_fields = ['name', 'sku', 'group', 'created_at']

    @action(detail=True, methods=['get'], url_path='supplier-items')
    def supplier_items(self, request, pk=None):
        product = self.get_object()
        qs = product.supplier_price_items.select_related('supplier', 'price_list').order_by('-created_at')
        page = self.paginate_queryset(qs)
        if page is not None:
            return self.get_paginated_response(PriceListItemSerializer(page, many=True).data)
        return Response(PriceListItemSerializer(qs, many=True).data)
