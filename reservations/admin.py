# reservations/admin.py
import csv
from django.contrib import admin
from django.http import HttpResponse
from django.utils.html import format_html
from .models import Customer, Reservation


def export_as_csv(modeladmin, request, queryset):
    """選択した予約をCSV出力"""
    response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    response['Content-Disposition'] = 'attachment; filename="reservations.csv"'

    writer = csv.writer(response)
    writer.writerow(['来園日', '来園時間', '顧客名', '電話番号', '人数', 'ステータス', '担当スタッフ', '備考'])

    for obj in queryset:
        writer.writerow([
            obj.visit_date,
            obj.visit_time,
            obj.customer.name,
            obj.customer.phone,
            obj.num_people,
            obj.get_status_display(),
            obj.staff.username if obj.staff else '',
            obj.note,
        ])
    return response

export_as_csv.short_description = '選択した予約をCSV出力'


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'email', 'created_at')
    search_fields = ('name', 'phone', 'email')


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('visit_date', 'visit_time', 'customer', 'num_people', 'status', 'colored_status', 'staff')
    list_editable = ('status',)  # 一覧から直接編集可能に
    list_filter = ('status', 'visit_date')
    search_fields = ('customer__name',)
    ordering = ('visit_date', 'visit_time')
    actions = [export_as_csv]

    def colored_status(self, obj):
        colors = {
            'pending': '#f0ad4e',
            'confirmed': '#5cb85c',
            'cancelled': '#d9534f',
        }
        color = colors.get(obj.status, '#999')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 4px;">{}</span>',
            color,
            obj.get_status_display()
        )

    colored_status.short_description = 'ステータス表示'