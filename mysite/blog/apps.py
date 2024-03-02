from django.apps import AppConfig


class BlogConfig(AppConfig):
    verbose_name = "Articles"
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'blog'
