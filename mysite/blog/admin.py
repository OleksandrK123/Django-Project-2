from django.contrib import admin, messages
from django.utils.safestring import mark_safe

from .models import Article, Category


# Register your models here.
@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    fields = ["title", "slug", "content", "photo", "cat", "tags"]
    readonly_fields = ["slug"]
    filter_horizontal = ["tags"]
    list_display = ("title", "photo", "time_create", "is_published", "cat")
    list_display_links = ("title",)
    ordering = ["time_create", "title"]
    list_editable = ("is_published",)
    list_per_page = 5
    actions = ["set_published", "set_draft"]
    search_fields = ["title", "cat__name"]
    list_filter = ["cat__name", "is_published"]

    @admin.display(description="Краткое описание", ordering="content")
    def post_photo(self, article: Article):
        if article.photo:
            return mark_safe(f"<img src='{article.photo.url}' width=50>")

    @admin.action(description="Опубликовать записи")
    def set_published(self, request, queryset):
        count = queryset.update(is_published=Article.Status.PUBLISHED)
        self.message_user(request, f"Изменено {count} записей")

    @admin.action(description="Снять с публикации")
    def set_draft(self, request, queryset):
        count = queryset.update(is_published=Article.Status.DRAFT)
        self.message_user(request, f"{count} записей снято с публикации", messages.WARNING)


@admin.register(Category)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    list_display_links = ("id", "name")
