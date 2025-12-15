from django.apps import AppConfig


class BaseConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "base"


    def ready(self):
            import base.signals   # when django application boots up it loads all the app configurations.