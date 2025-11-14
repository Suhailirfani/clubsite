from django.apps import AppConfig


class ClubhomeConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'clubhome'

    def ready(self):
        import clubhome.signals
