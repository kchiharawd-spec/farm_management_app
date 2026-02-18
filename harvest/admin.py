# harvest/admin.py
from django.contrib import admin
from .models import AreaSetting, FarmSetting, SizeRatio, PackSetting, HarvestRecord, DailyPlan


@admin.register(AreaSetting)
class AreaSettingAdmin(admin.ModelAdmin):
    list_display = ('name', 'area_type', 'is_active')
    list_editable = ('is_active',)


@admin.register(FarmSetting)
class FarmSettingAdmin(admin.ModelAdmin):
    list_display = ('consumption_per_person_g', 'carryover_rate', 'updated_at')


@admin.register(SizeRatio)
class SizeRatioAdmin(admin.ModelAdmin):
    list_display = ('season_name', 'start_month', 'end_month', 'large_ratio', 'medium_ratio', 'small_ratio')


@admin.register(PackSetting)
class PackSettingAdmin(admin.ModelAdmin):
    list_display = ('grade', 'weight_g', 'price')


@admin.register(HarvestRecord)
class HarvestRecordAdmin(admin.ModelAdmin):
    list_display = ('date', 'area', 'total_kg', 'staff')
    list_filter = ('area', 'date')
    ordering = ('-date',)


@admin.register(DailyPlan)
class DailyPlanAdmin(admin.ModelAdmin):
    list_display = ('date', 'open_area_count', 'picking_stock_g', 'carryover_g', 'estimated_capacity')
    ordering = ('-date',)