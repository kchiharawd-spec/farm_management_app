# attendance/admin.py
from django.contrib import admin
from django.utils.html import format_html
from datetime import datetime, date
from .models import Attendance, Shift


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('date', 'staff', 'clock_in', 'clock_out', 'status', 'working_hours_display')
    list_filter = ('status', 'date', 'staff')
    search_fields = ('staff__username',)
    ordering = ('-date',)

    def working_hours_display(self, obj):
        """勤務時間を計算して表示"""
        if obj.clock_in and obj.clock_out:
            start = datetime.combine(date.today(), obj.clock_in)
            end = datetime.combine(date.today(), obj.clock_out)
            delta = end - start
            hours = delta.seconds // 3600
            minutes = (delta.seconds % 3600) // 60
            return format_html(
                '<span style="color: #5cb85c; font-weight: bold;">{}時間{}分</span>',
                hours, minutes
            )
        return format_html('<span style="color: #d9534f;">未打刻</span>')

    working_hours_display.short_description = '勤務時間'

    def changelist_view(self, request, extra_context=None):
        """一覧画面に月次集計を追加"""
        extra_context = extra_context or {}

        # 月ごとにスタッフの勤務時間を集計
        attendances = Attendance.objects.filter(
            clock_in__isnull=False,
            clock_out__isnull=False
        ).select_related('staff')

        monthly_summary = {}
        for att in attendances:
            key = (att.date.strftime('%Y年%m月'), att.staff.username)
            start = datetime.combine(date.today(), att.clock_in)
            end = datetime.combine(date.today(), att.clock_out)
            delta = end - start
            minutes = delta.seconds // 60
            if key not in monthly_summary:
                monthly_summary[key] = 0
            monthly_summary[key] += minutes

        # 表示用に整形
        summary_list = []
        for (month, username), total_minutes in sorted(monthly_summary.items()):
            hours = total_minutes // 60
            minutes = total_minutes % 60
            summary_list.append({
                'month': month,
                'username': username,
                'total': f'{hours}時間{minutes}分'
            })

        extra_context['monthly_summary'] = summary_list
        return super().changelist_view(request, extra_context=extra_context)


@admin.register(Shift)
class ShiftAdmin(admin.ModelAdmin):
    list_display = ('date', 'staff', 'start_time', 'end_time')
    list_filter = ('date', 'staff')
    search_fields = ('staff__username',)
    ordering = ('date', 'start_time')