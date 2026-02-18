# reservations/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Reservation, Customer
from .forms import ReservationForm, CustomerForm
from django.http import JsonResponse


@login_required
def reservation_list(request):
    """予約一覧"""
    reservations = Reservation.objects.all().select_related('customer', 'staff')

    # ステータスで絞り込み
    status = request.GET.get('status')
    if status:
        reservations = reservations.filter(status=status)

    context = {
        'reservations': reservations,
        'current_status': status,
    }
    return render(request, 'reservations/list.html', context)

def customer_search(request):
    """電話番号で顧客を検索するAPI"""
    phone = request.GET.get('phone', '')
    if phone:
        try:
            customer = Customer.objects.get(phone=phone)
            data = {
                'found': True,
                'id': customer.id,
                'name': customer.name,
                'phone': customer.phone,
                'email': customer.email,
                'note': customer.note,
            }
        except Customer.DoesNotExist:
            data = {'found': False}
    else:
        data = {'found': False}
    return JsonResponse(data)


@login_required
def reservation_create(request):
    """予約登録（顧客情報と同時登録）"""
    if request.method == 'POST':
        phone = request.POST.get('phone')
        name = request.POST.get('name')
        email = request.POST.get('email', '')
        customer_note = request.POST.get('customer_note', '')
        customer_id = request.POST.get('customer_id')

        # 既存顧客か新規かを判定
        if customer_id:
            customer = get_object_or_404(Customer, pk=customer_id)
        else:
            customer, _ = Customer.objects.get_or_create(
                phone=phone,
                defaults={
                    'name': name,
                    'email': email,
                    'note': customer_note,
                }
            )

        # 予約を作成
        reservation = Reservation(
            customer=customer,
            visit_date=request.POST.get('visit_date'),
            visit_time=request.POST.get('visit_time'),
            num_people=request.POST.get('num_people'),
            status=request.POST.get('status', 'pending'),
            note=request.POST.get('note', ''),
        )
        staff_id = request.POST.get('staff')
        if staff_id:
            from accounts.models import User
            reservation.staff = User.objects.get(pk=staff_id)
        reservation.save()

        messages.success(request, '予約を登録しました。')
        return redirect('reservation_list')

    # スタッフ一覧をフォームに渡す
    from accounts.models import User
    staffs = User.objects.all()
    return render(request, 'reservations/form.html', {'staffs': staffs, 'title': '予約登録'})

@login_required
def reservation_edit(request, pk):
    """予約編集"""
    reservation = get_object_or_404(Reservation, pk=pk)
    if request.method == 'POST':
        form = ReservationForm(request.POST, instance=reservation)
        if form.is_valid():
            form.save()
            messages.success(request, '予約を更新しました。')
            return redirect('reservation_list')
    else:
        form = ReservationForm(instance=reservation)

    return render(request, 'reservations/form.html', {'form': form, 'title': '予約編集'})


@login_required
def reservation_delete(request, pk):
    """予約削除"""
    reservation = get_object_or_404(Reservation, pk=pk)
    if request.method == 'POST':
        reservation.delete()
        messages.success(request, '予約を削除しました。')
        return redirect('reservation_list')

    return render(request, 'reservations/confirm_delete.html', {'reservation': reservation})