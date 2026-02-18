# accounts/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    """カスタムユーザーモデル"""
    
    class Role(models.TextChoices):
        ADMIN = 'admin', '管理者'
        STAFF = 'staff', '作業者'
    
    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.STAFF,
        verbose_name='役割'
    )
    phone = models.CharField(
        max_length=15,
        blank=True,
        verbose_name='電話番号'
    )
    
    def is_admin(self):
        return self.role == self.Role.ADMIN
    
    def is_staff_role(self):
        return self.role == self.Role.STAFF

    class Meta:
        verbose_name = 'ユーザー'
        verbose_name_plural = 'ユーザー一覧'