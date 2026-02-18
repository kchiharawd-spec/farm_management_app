# reservations/models.py
from django.db import models
from accounts.models import User


class Customer(models.Model):
    """顧客モデル"""
    name = models.CharField(max_length=100, verbose_name='氏名')
    phone = models.CharField(max_length=15, verbose_name='電話番号')
    email = models.EmailField(blank=True, verbose_name='メールアドレス')
    note = models.TextField(blank=True, verbose_name='備考')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='登録日時')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = '顧客'
        verbose_name_plural = '顧客一覧'


class Reservation(models.Model):
    """予約モデル"""

    class Status(models.TextChoices):
        PENDING = 'pending', '仮予約'
        CONFIRMED = 'confirmed', '確定'
        CANCELLED = 'cancelled', 'キャンセル'

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        verbose_name='顧客'
    )
    staff = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='担当スタッフ'
    )
    visit_date = models.DateField(verbose_name='来園日')
    visit_time = models.TimeField(verbose_name='来園時間')
    num_people = models.PositiveIntegerField(verbose_name='人数')
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name='予約ステータス'
    )
    note = models.TextField(blank=True, verbose_name='備考')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='予約日時')

    def __str__(self):
        return f'{self.visit_date} {self.customer.name} ({self.get_status_display()})'

    class Meta:
        verbose_name = '予約'
        verbose_name_plural = '予約一覧'
        ordering = ['visit_date', 'visit_time']