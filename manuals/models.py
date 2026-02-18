# manuals/models.py
from django.db import models
from accounts.models import User


class Category(models.Model):
    """マニュアルカテゴリ"""
    name = models.CharField(max_length=50, verbose_name='カテゴリ名')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'カテゴリ'
        verbose_name_plural = 'カテゴリ一覧'


class Manual(models.Model):
    """マニュアルモデル"""
    title = models.CharField(max_length=200, verbose_name='タイトル')
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='カテゴリ'
    )
    content = models.TextField(verbose_name='内容')
    author = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='作成者'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='作成日時')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新日時')

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'マニュアル'
        verbose_name_plural = 'マニュアル一覧'
        ordering = ['-updated_at']


class Comment(models.Model):
    """マニュアルへのコメント"""
    manual = models.ForeignKey(
        Manual,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='マニュアル'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='投稿者'
    )
    content = models.TextField(verbose_name='コメント')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='投稿日時')

    def __str__(self):
        return f'{self.manual.title} - {self.author.username}'

    class Meta:
        verbose_name = 'コメント'
        verbose_name_plural = 'コメント一覧'
        ordering = ['created_at']