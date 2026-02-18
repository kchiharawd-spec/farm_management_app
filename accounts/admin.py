# accounts/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    # 一覧画面に表示する項目
    list_display = ('username', 'email', 'role', 'phone', 'is_active')
    # 絞り込みフィルター
    list_filter = ('role', 'is_active')
    # 編集画面にroleとphoneを追加
    fieldsets = UserAdmin.fieldsets + (
        ('追加情報', {'fields': ('role', 'phone')}),
    )