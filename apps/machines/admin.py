from django.contrib import admin

from apps.machines.models import Machine


@admin.register(Machine)
class MachineAdmin(admin.ModelAdmin):
    list_display = ('name', 'reference', 'branch', 'created_at', 'updated_at')
    list_filter = ('branch', 'created_at')
    search_fields = ('name', 'reference', 'description')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('name',)
