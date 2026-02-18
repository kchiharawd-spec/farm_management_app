# attendance/models.py
from django.db import models
from accounts.models import User


class Attendance(models.Model):
    """勤怠モデル（打刻）"""

    class Status(models.TextChoices):
        PRESENT = 'present', '出勤'
        ABSENT = 'absent', '欠勤'
        LATE = 'late', '遅刻'

    staff = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='スタッフ'
    )
    date = models.DateField(verbose_name='勤務日')
    clock_in = models.TimeField(null=True, blank=True, verbose_name='出勤時間')
    clock_out = models.TimeField(null=True, blank=True, verbose_name='退勤時間')
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PRESENT,
        verbose_name='ステータス'
    )
    note = models.TextField(blank=True, verbose_name='備考')

    @property
    def display_status(self):
        """打刻状況に基づいた表示ステータス"""
        if self.clock_in and self.clock_out:
            return '退勤済み'
        elif self.clock_in:
            return '出勤中'
        else:
            return '未出勤'

    @property
    def display_status_badge(self):
        """Bootstrapバッジ用のカラークラス"""
        if self.clock_in and self.clock_out:
            return 'secondary'
        elif self.clock_in:
            return 'success'
        else:
            return 'warning'

    def working_hours(self):
        """勤務時間を計算"""
        if self.clock_in and self.clock_out:
            from datetime import datetime, date
            start = datetime.combine(date.today(), self.clock_in)
            end = datetime.combine(date.today(), self.clock_out)
            delta = end - start
            hours = delta.seconds // 3600
            minutes = (delta.seconds % 3600) // 60
            return f'{hours}時間{minutes}分'
        return '未打刻'

    def __str__(self):
        return f'{self.date} {self.staff.username} {self.get_status_display()}'

    class Meta:
        verbose_name = '勤怠'
        verbose_name_plural = '勤怠一覧'
        ordering = ['-date']
        unique_together = ('staff', 'date')


class Shift(models.Model):
    """シフトモデル"""
    staff = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='スタッフ'
    )
    date = models.DateField(verbose_name='勤務日')
    start_time = models.TimeField(verbose_name='開始時間')
    end_time = models.TimeField(verbose_name='終了時間')
    note = models.TextField(blank=True, verbose_name='備考')

    def __str__(self):
        return f'{self.date} {self.staff.username} {self.start_time}〜{self.end_time}'

    class Meta:
        verbose_name = 'シフト'
        verbose_name_plural = 'シフト一覧'
        ordering = ['date', 'start_time']
        unique_together = ('staff', 'date')