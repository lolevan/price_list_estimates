from django.contrib import admin
from .models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'customer_name', 'status', 'created_at')
    search_fields = ('name', 'customer_name')
    list_filter = ('status',)
