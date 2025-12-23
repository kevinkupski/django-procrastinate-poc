"""
Django app configuration for hello.
"""

import logging

from django.apps import AppConfig

logger = logging.getLogger(__name__)


class HelloConfig(AppConfig):
    """Configuration for the hello Django app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "hello"

    def ready(self):
        """Called when the app is ready."""
        from .connection_monitor import start_connection_monitor

        # Start the connection pool monitor with 5-second interval
        logger.info("Starting connection pool monitor...")
        start_connection_monitor(interval=5)
