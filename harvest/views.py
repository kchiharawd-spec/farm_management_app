# harvest/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import (
    HarvestRecord, DailyPlan, FarmSetting,
    SizeRatio, PackSetting, AreaSetting
)


def calc_daily_plan(date, open_area_count):
    """日別運営計画を計算して保存"""
    setting = FarmSetting.objects.first()
    carryover_rate = setting.carryover_rate if setting else 0.3

    # 前日の繰越在庫を取得
    from datetime import timedelta
    yesterday = date - timedelta(days=1)
    yesterday_plan = DailyPlan.objects.filter(date=yesterday).first()
    if yesterday_plan:
        carryover_g = yesterday_plan.picking_stock_g * carryover_rate
    else:
        carryover_g = 0

    # 当日の収穫量を取得（収穫エリアのみ）
    harvest_records = HarvestRecord.objects.filter(
        date=date,
        area__area_type='harvest'
    )
    total_harvest_g = sum(r.total_kg * 1000 for r in harvest_records)

    # いちご狩りエリア分の収穫量を按分（解放エリア数/3）
    picking_harvest_g = total_harvest_g * (open_area_count / 3)

    # 当日のいちご狩り用在庫
    picking_stock_g = carryover_g + picking_harvest_g

    # DailyPlanを保存
    plan, _ = DailyPlan.objects.update_or_create(
        date=date,
        defaults={
            'open_area_count': open_area_count,
            'picking_stock_g': picking_stock_g,
            'carryover_g': carryover_g,
        }
    )
    return plan


def calc_pack_estimate(date, harvest_total_kg):
    """パック数予測を計算"""
    month = date.month

    # 該当月の玉サイズ割合を取得
    size_ratio = SizeRatio.objects.filter(
        start_month__lte=month,
        end_month__gte=month
    ).first()

    if not size_ratio:
        return None

    total_g = harvest_total_kg * 1000
    large_g = total_g * size_ratio.large_ratio
    medium_g = total_g * size_ratio.medium_ratio
    small_g = total_g * size_ratio.small_ratio

    # パック設定を取得
    pack_settings = {p.grade: p for p in PackSetting.objects.all()}

    result = {}
    if 'large' in pack_settings:
        result['large'] = {
            'label': '大玉パック',
            'count': int(large_g / pack_settings['large'].weight_g),
            'weight_g': pack_settings['large'].weight_g,
            'price': pack_settings['large'].price,
        }
    if 'medium' in pack_settings:
        result['medium'] = {
            'label': '中玉パック',
            'count': int(medium_g / pack_settings['medium'].weight_g),
            'weight_g': pack_settings['medium'].weight_g,
            'price': pack_settings['medium'].price,
        }
    if 'small' in pack_settings:
        result['small'] = {
            'label': '小玉パック',
            'count': int(small_g / pack_settings['small'].weight_g),
            'weight_g': pack_settings['small'].weight_g,
            'price': pack_settings['small'].price,
        }
    return result


@login_required
def harvest_dashboard(request):
    """収穫・在庫ダッシュボード"""
    today = timezone.now().date()

    # 今日の運営計画
    today_plan = DailyPlan.objects.filter(date=today).first()

    # 今日の収穫記録
    today_harvests = HarvestRecord.objects.filter(
        date=today
    ).select_related('area', 'staff')

    # 今日の総収穫量
    total_kg = sum(r.total_kg for r in today_harvests)

    # パック数予測
    pack_estimate = calc_pack_estimate(today, total_kg) if total_kg > 0 else None

    # 今日の予約数
    from reservations.models import Reservation
    today_reservations_count = Reservation.objects.filter(
        visit_date=today,
        status__in=['pending', 'confirmed']
    ).aggregate(total=__import__('django.db.models', fromlist=['Sum']).Sum('num_people'))['total'] or 0

    context = {
        'today': today,
        'today_plan': today_plan,
        'today_harvests': today_harvests,
        'total_kg': total_kg,
        'pack_estimate': pack_estimate,
        'today_reservations_count': today_reservations_count,
    }
    return render(request, 'harvest/dashboard.html', context)


@login_required
def harvest_record_create(request):
    """収穫記録登録"""
    from accounts.models import User
    from datetime import date as date_type

    if request.method == 'POST':
        area_id = request.POST.get('area')
        total_kg = float(request.POST.get('total_kg', 0))
        date_str = request.POST.get('date')
        staff_id = request.POST.get('staff')
        note = request.POST.get('note', '')
        open_area_count = int(request.POST.get('open_area_count', 1))

        date = date_type.fromisoformat(date_str)
        area = AreaSetting.objects.get(pk=area_id)
        staff = User.objects.get(pk=staff_id) if staff_id else None

        HarvestRecord.objects.create(
            date=date,
            area=area,
            total_kg=total_kg,
            staff=staff,
            note=note,
        )

        calc_daily_plan(date, open_area_count)

        messages.success(request, f'収穫記録を登録しました。（{total_kg}kg）')
        return redirect('harvest_dashboard')

    # GET
    areas = AreaSetting.objects.filter(is_active=True)
    staffs = User.objects.all()
    today = timezone.now().date()

    context = {
        'areas': areas,
        'staffs': staffs,
        'today': today,
    }
    return render(request, 'harvest/record_form.html', context)