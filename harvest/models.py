# harvest/models.py
from django.db import models
from accounts.models import User


class AreaSetting(models.Model):
    """エリア設定"""

    class AreaType(models.TextChoices):
        HARVEST = 'harvest', '収穫エリア'
        PICKING = 'picking', 'いちご狩りエリア'

    name = models.CharField(max_length=50, verbose_name='エリア名')
    area_type = models.CharField(
        max_length=10,
        choices=AreaType.choices,
        verbose_name='エリア種別'
    )
    is_active = models.BooleanField(default=True, verbose_name='有効')

    def __str__(self):
        return f'{self.name}（{self.get_area_type_display()}）'

    class Meta:
        verbose_name = 'エリア設定'
        verbose_name_plural = 'エリア設定一覧'


class FarmSetting(models.Model):
    """農園全体の設定"""
    consumption_per_person_g = models.PositiveIntegerField(
        default=150,
        verbose_name='1人あたり消費量(g)'
    )
    carryover_rate = models.FloatField(
        default=0.3,
        verbose_name='翌日繰越率'
    )
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新日時')

    def __str__(self):
        return '農園設定'

    class Meta:
        verbose_name = '農園設定'
        verbose_name_plural = '農園設定'


class SizeRatio(models.Model):
    """玉サイズ割合設定（時期ごと）"""
    season_name = models.CharField(max_length=50, verbose_name='時期名')
    start_month = models.PositiveIntegerField(verbose_name='開始月')
    end_month = models.PositiveIntegerField(verbose_name='終了月')
    large_ratio = models.FloatField(default=0.3, verbose_name='大玉割合')
    medium_ratio = models.FloatField(default=0.5, verbose_name='中玉割合')
    small_ratio = models.FloatField(default=0.2, verbose_name='小玉割合')

    def __str__(self):
        return f'{self.season_name}（{self.start_month}月〜{self.end_month}月）'

    class Meta:
        verbose_name = '玉サイズ割合'
        verbose_name_plural = '玉サイズ割合一覧'


class PackSetting(models.Model):
    """パック設定"""

    class Grade(models.TextChoices):
        LARGE = 'large', '大玉パック'
        MEDIUM = 'medium', '中玉パック'
        SMALL = 'small', '小玉パック'

    grade = models.CharField(
        max_length=10,
        choices=Grade.choices,
        unique=True,
        verbose_name='グレード'
    )
    weight_g = models.PositiveIntegerField(verbose_name='1パックあたり重量(g)')
    price = models.PositiveIntegerField(default=0, verbose_name='販売価格(円)')

    def __str__(self):
        return f'{self.get_grade_display()}（{self.weight_g}g）'

    class Meta:
        verbose_name = 'パック設定'
        verbose_name_plural = 'パック設定一覧'


class HarvestRecord(models.Model):
    """収穫記録"""
    date = models.DateField(verbose_name='収穫日')
    area = models.ForeignKey(
        AreaSetting,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='エリア'
    )
    total_kg = models.FloatField(verbose_name='収穫量(kg)')
    staff = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='担当者'
    )
    note = models.TextField(blank=True, verbose_name='備考')

    def __str__(self):
        return f'{self.date} {self.area} {self.total_kg}kg'

    class Meta:
        verbose_name = '収穫記録'
        verbose_name_plural = '収穫記録一覧'
        ordering = ['-date']


class DailyPlan(models.Model):
    """日別運営計画（解放エリア数・在庫予測）"""
    date = models.DateField(unique=True, verbose_name='日付')
    open_area_count = models.PositiveIntegerField(
        default=1,
        verbose_name='解放エリア数'
    )
    picking_stock_g = models.FloatField(
        default=0,
        verbose_name='いちご狩り用在庫(g)'
    )
    carryover_g = models.FloatField(
        default=0,
        verbose_name='繰越在庫(g)'
    )

    @property
    def estimated_capacity(self):
        """予約可能人数目安を計算"""
        try:
            setting = FarmSetting.objects.first()
            consumption = setting.consumption_per_person_g if setting else 150
        except Exception:
            consumption = 150
        if consumption == 0:
            return 0
        return int(self.picking_stock_g / consumption)

    def __str__(self):
        return f'{self.date} 解放{self.open_area_count}エリア 目安{self.estimated_capacity}人'

    class Meta:
        verbose_name = '日別運営計画'
        verbose_name_plural = '日別運営計画一覧'
        ordering = ['-date']