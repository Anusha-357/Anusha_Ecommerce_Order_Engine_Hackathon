from django.apps import AppConfig

class SimConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'sim'

    def ready(self):
        # Import event bus to connect signals
        import sim.core.event_bus
        import sim.services.logging_service
