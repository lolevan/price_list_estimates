from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter

from catalog.views import CatalogProductViewSet
from estimates.views import EstimateItemViewSet, EstimateViewSet, ProjectEstimateListAPIView, ProjectEstimateUploadAPIView
from projects.views import ProjectViewSet
from suppliers.views import PriceListItemViewSet, PriceListViewSet, SupplierPriceListListAPIView, SupplierPriceListUploadAPIView, SupplierViewSet
from common.views import TaskStatusAPIView

router = DefaultRouter()
router.register(r'suppliers', SupplierViewSet, basename='supplier')
router.register(r'price-lists', PriceListViewSet, basename='price-list')
router.register(r'price-list-items', PriceListItemViewSet, basename='price-list-item')
router.register(r'products', CatalogProductViewSet, basename='product')
router.register(r'projects', ProjectViewSet, basename='project')
router.register(r'estimates', EstimateViewSet, basename='estimate')
router.register(r'estimate-items', EstimateItemViewSet, basename='estimate-item')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('users.urls')),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/suppliers/<uuid:supplier_id>/price-lists/', SupplierPriceListListAPIView.as_view(), name='supplier-price-lists'),
    path('api/suppliers/<uuid:supplier_id>/price-lists/upload/', SupplierPriceListUploadAPIView.as_view(), name='supplier-price-list-upload'),
    path('api/projects/<uuid:project_id>/estimates/', ProjectEstimateListAPIView.as_view(), name='project-estimates'),
    path('api/projects/<uuid:project_id>/estimates/upload/', ProjectEstimateUploadAPIView.as_view(), name='project-estimate-upload'),
    path('api/tasks/<str:task_id>/status/', TaskStatusAPIView.as_view(), name='task-status'),
    path('api/', include(router.urls)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
