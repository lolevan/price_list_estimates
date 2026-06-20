from django.conf import settings
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from catalog.models import CatalogProduct
from common.utils import file_sha256
from imports_app.excel import preview_excel
from projects.models import Project
from .models import Estimate, EstimateItem
from .serializers import (
    EstimateSerializer,
    EstimateItemSerializer,
    EstimateUploadSerializer,
    EstimateParseRequestSerializer,
    ManualMatchSerializer,
    MarkNoMatchSerializer,
)
from .tasks import parse_estimate, match_estimate_items
from matching.services import EstimateMatchingService


class ProjectEstimateListAPIView(APIView):
    def get(self, request, project_id):
        project = Project.objects.get(id=project_id)
        qs = project.estimates.all()
        return Response(EstimateSerializer(qs, many=True).data)


class ProjectEstimateUploadAPIView(APIView):
    def post(self, request, project_id):
        project = Project.objects.get(id=project_id)
        serializer = EstimateUploadSerializer(
            data=request.data,
            context={'max_upload_size_mb': settings.MAX_UPLOAD_SIZE_MB},
        )
        serializer.is_valid(raise_exception=True)
        uploaded_file = serializer.validated_data['file']
        name = serializer.validated_data.get('name') or uploaded_file.name
        estimate = Estimate.objects.create(
            project=project,
            name=name,
            original_file=uploaded_file,
            original_filename=uploaded_file.name,
            file_hash=file_sha256(uploaded_file),
            uploaded_by=request.user,
        )
        return Response(EstimateSerializer(estimate).data, status=status.HTTP_201_CREATED)


class EstimateViewSet(viewsets.ModelViewSet):
    queryset = Estimate.objects.select_related('project', 'uploaded_by').all()
    serializer_class = EstimateSerializer
    search_fields = ['name', 'project__name', 'original_filename']
    ordering_fields = ['uploaded_at', 'status', 'name']

    @action(detail=True, methods=['post'])
    def preview(self, request, pk=None):
        estimate = self.get_object()
        data = preview_excel(estimate.original_file.path)
        estimate.status = Estimate.Status.PREVIEWED
        estimate.save(update_fields=['status', 'updated_at'])
        return Response(data)

    @action(detail=True, methods=['post'])
    def parse(self, request, pk=None):
        estimate = self.get_object()
        serializer = EstimateParseRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        estimate.mapping = serializer.validated_data['mapping']
        estimate.status = Estimate.Status.PARSING
        estimate.error_message = ''
        estimate.save(update_fields=['mapping', 'status', 'error_message', 'updated_at'])
        task = parse_estimate.delay(str(estimate.id))
        estimate.task_id = task.id
        estimate.save(update_fields=['task_id', 'updated_at'])
        return Response({'task_id': task.id, 'status': estimate.status})

    @action(detail=True, methods=['post'])
    def match(self, request, pk=None):
        estimate = self.get_object()
        estimate.status = Estimate.Status.MATCHING
        estimate.error_message = ''
        task = match_estimate_items.delay(str(estimate.id))
        estimate.task_id = task.id
        estimate.save(update_fields=['status', 'error_message', 'task_id', 'updated_at'])
        return Response({'task_id': task.id, 'status': estimate.status})

    @action(detail=True, methods=['get'])
    def status(self, request, pk=None):
        estimate = self.get_object()
        return Response({
            'id': estimate.id,
            'project': estimate.project_id,
            'project_name': estimate.project.name,
            'name': estimate.name,
            'original_filename': estimate.original_filename,
            'status': estimate.status,
            'total_rows': estimate.total_rows,
            'processed_rows': estimate.processed_rows,
            'success_rows': estimate.success_rows,
            'error_rows': estimate.error_rows,
            'error_message': estimate.error_message,
            'task_id': estimate.task_id,
        })

    @action(detail=True, methods=['get'], url_path='items')
    def items(self, request, pk=None):
        estimate = self.get_object()
        qs = EstimateItem.objects.filter(estimate=estimate).select_related('catalog_product')
        page = self.paginate_queryset(qs)
        if page is not None:
            return self.get_paginated_response(EstimateItemSerializer(page, many=True).data)
        return Response(EstimateItemSerializer(qs, many=True).data)


class EstimateItemViewSet(viewsets.ModelViewSet):
    queryset = EstimateItem.objects.select_related('estimate', 'catalog_product').all()
    serializer_class = EstimateItemSerializer
    search_fields = ['item_code', 'raw_name', 'section', 'catalog_product__name']
    ordering_fields = ['row_number', 'match_confidence', 'created_at']

    @action(detail=True, methods=['patch'], url_path='match')
    def manual_match(self, request, pk=None):
        item = self.get_object()
        serializer = ManualMatchSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = CatalogProduct.objects.get(id=serializer.validated_data['catalog_product'])
        item.catalog_product = product
        item.match_status = EstimateItem.MatchStatus.MANUALLY_MATCHED
        item.match_source = EstimateItem.MatchSource.MANUAL
        item.match_confidence = '1.0'
        item.no_match_reason = ''
        item.match_explanation = 'Сопоставлено вручную пользователем.'
        item.save()
        return Response(EstimateItemSerializer(item).data)

    @action(detail=True, methods=['patch'], url_path='mark-no-match')
    def mark_no_match(self, request, pk=None):
        item = self.get_object()
        serializer = MarkNoMatchSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item.catalog_product = None
        item.match_status = EstimateItem.MatchStatus.NO_MATCH
        item.match_source = EstimateItem.MatchSource.MANUAL
        item.match_confidence = '0'
        item.no_match_reason = serializer.validated_data.get('reason', '')
        item.match_explanation = 'Позиция явно отмечена как без соответствия.'
        item.save()
        return Response(EstimateItemSerializer(item).data)

    @action(detail=True, methods=['post'], url_path='rematch')
    def rematch(self, request, pk=None):
        item = self.get_object()
        service = EstimateMatchingService()
        service.apply_to_item(item)
        item.refresh_from_db()
        return Response(EstimateItemSerializer(item).data)
