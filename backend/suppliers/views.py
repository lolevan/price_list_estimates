from django.conf import settings
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from common.utils import file_sha256
from imports_app.excel import preview_excel
from .models import Supplier, PriceList, PriceListItem
from .serializers import (
    SupplierSerializer,
    PriceListSerializer,
    PriceListItemSerializer,
    PriceListUploadSerializer,
    ParseRequestSerializer,
)
from .tasks import parse_supplier_price_list


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    search_fields = ['name', 'inn']
    ordering_fields = ['name', 'inn', 'currency', 'created_at']


class SupplierPriceListListAPIView(APIView):
    def get(self, request, supplier_id):
        supplier = Supplier.objects.get(id=supplier_id)
        qs = supplier.price_lists.all()
        serializer = PriceListSerializer(qs, many=True)
        return Response(serializer.data)


class SupplierPriceListUploadAPIView(APIView):
    def post(self, request, supplier_id):
        supplier = Supplier.objects.get(id=supplier_id)
        serializer = PriceListUploadSerializer(
            data=request.data,
            context={'max_upload_size_mb': settings.MAX_UPLOAD_SIZE_MB},
        )
        serializer.is_valid(raise_exception=True)
        uploaded_file = serializer.validated_data['file']
        price_list = PriceList.objects.create(
            supplier=supplier,
            original_file=uploaded_file,
            original_filename=uploaded_file.name,
            file_hash=file_sha256(uploaded_file),
            uploaded_by=request.user,
        )
        return Response(PriceListSerializer(price_list).data, status=status.HTTP_201_CREATED)


class PriceListViewSet(viewsets.ModelViewSet):
    queryset = PriceList.objects.select_related('supplier', 'uploaded_by').all()
    serializer_class = PriceListSerializer
    search_fields = ['original_filename', 'supplier__name']
    ordering_fields = ['uploaded_at', 'status', 'original_filename']

    @action(detail=True, methods=['post'])
    def preview(self, request, pk=None):
        price_list = self.get_object()
        data = preview_excel(price_list.original_file.path)
        price_list.status = PriceList.Status.PREVIEWED
        price_list.save(update_fields=['status', 'updated_at'])
        return Response(data)

    @action(detail=True, methods=['post'])
    def parse(self, request, pk=None):
        price_list = self.get_object()
        serializer = ParseRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        price_list.mapping = serializer.validated_data['mapping']
        price_list.status = PriceList.Status.PARSING
        price_list.error_message = ''
        price_list.save(update_fields=['mapping', 'status', 'error_message', 'updated_at'])
        task = parse_supplier_price_list.delay(str(price_list.id))
        price_list.task_id = task.id
        price_list.save(update_fields=['task_id', 'updated_at'])
        return Response({'task_id': task.id, 'status': price_list.status})

    @action(detail=True, methods=['get'])
    def status(self, request, pk=None):
        price_list = self.get_object()
        return Response({
            'id': price_list.id,
            'supplier': price_list.supplier_id,
            'supplier_name': price_list.supplier.name,
            'original_filename': price_list.original_filename,
            'status': price_list.status,
            'total_rows': price_list.total_rows,
            'processed_rows': price_list.processed_rows,
            'success_rows': price_list.success_rows,
            'error_rows': price_list.error_rows,
            'error_message': price_list.error_message,
            'task_id': price_list.task_id,
        })

    @action(detail=True, methods=['get'], url_path='items')
    def items(self, request, pk=None):
        price_list = self.get_object()
        qs = PriceListItem.objects.filter(price_list=price_list).select_related('supplier', 'catalog_product')
        page = self.paginate_queryset(qs)
        if page is not None:
            return self.get_paginated_response(PriceListItemSerializer(page, many=True).data)
        return Response(PriceListItemSerializer(qs, many=True).data)


class PriceListItemViewSet(viewsets.ModelViewSet):
    queryset = PriceListItem.objects.select_related('price_list', 'supplier', 'catalog_product').all()
    serializer_class = PriceListItemSerializer
    search_fields = ['supplier_sku', 'raw_name', 'product_group']
    ordering_fields = ['row_number', 'price', 'created_at']
