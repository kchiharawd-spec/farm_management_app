# manuals/admin.py
from django.contrib import admin
from .models import Category, Manual, Comment


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)


@admin.register(Manual)
class ManualAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'author', 'created_at', 'updated_at')
    list_filter = ('category',)
    search_fields = ('title', 'content')
    ordering = ('-updated_at',)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('manual', 'author', 'created_at')
    search_fields = ('manual__title', 'author__username')
    ordering = ('created_at',)