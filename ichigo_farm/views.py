# ichigo_farm/views.py
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from reservations.models import Reservation
from attendance.models import Attendance
from django.utils import timezone


@login_required
def dashboard(request):
    today = timezone.now().date()

    # 今日の予約
    today_reservations = Reservation.objects.filter(
        visit_date=today
    ).select_related('customer', 'staff')

    # 予約のステータス別件数
    pending_count = Reservation.objects.filter(status='pending').count()
    confirmed_count = Reservation.objects.filter(status='confirmed').count()
    cancelled_count = Reservation.objects.filter(status='cancelled').count()

    # 今日の出勤者
    today_attendances = Attendance.objects.filter(
        date=today,
        clock_in__isnull=False
    ).select_related('staff')

    context = {
        'today': today,
        'today_reservations': today_reservations,
        'pending_count': pending_count,
        'confirmed_count': confirmed_count,
        'cancelled_count': cancelled_count,
        'today_attendances': today_attendances,
    }
    return render(request, 'dashboard.html', context)