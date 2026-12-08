from django.contrib import admin

from apps.inspections.models import Inspection


@admin.register(Inspection)
class InspectionAdmin(admin.ModelAdmin):
    list_display = (
        'machine',
        'inspection_date',
        'inspection_time',
        'has_anomaly',
        'criticality',
        'estimated_intervention_minutes',
        'created_by',
        'created_at',
    )
    list_filter = ('criticality', 'inspection_date', 'machine__branch', 'created_by')
    search_fields = (
        'machine__name',
        'machine__reference',
        'anomaly',
        'comment',
        'created_by__username',
    )
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-inspection_date', '-inspection_time', '-created_at')
    date_hierarchy = 'inspection_date'

    def has_anomaly(self, obj):
        return bool(obj.anomaly)

    has_anomaly.boolean = True
    has_anomaly.short_description = 'Anomalie'
