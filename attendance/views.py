# attendance/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Attendance


@login_required
def clock_view(request):
    today = timezone.now().date()
    now = timezone.now().time()

    # 今日の打刻レコードを取得（なければNone）
    attendance, created = Attendance.objects.get_or_create(
        staff=request.user,
        date=today,
        defaults={'status': Attendance.Status.PRESENT}
    )

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'clock_in':
            if attendance.clock_in:
                messages.warning(request, '既に出勤打刻済みです。')
            else:
                attendance.clock_in = now
                attendance.save()
                messages.success(request, f'出勤打刻しました：{now.strftime("%H:%M")}')

        elif action == 'clock_out':
            if not attendance.clock_in:
                messages.warning(request, '先に出勤打刻をしてください。')
            elif attendance.clock_out:
                messages.warning(request, '既に退勤打刻済みです。')
            else:
                attendance.clock_out = now
                attendance.save()
                messages.success(request, f'退勤打刻しました：{now.strftime("%H:%M")}')

        return redirect('clock')

    context = {
        'today': today,
        'attendance': attendance,
    }
    return render(request, 'attendance/clock.html', context)