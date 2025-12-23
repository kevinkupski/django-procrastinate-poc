"""
Connection pool monitor for logging database connection pool status.
"""

import logging
import threading

from django.db import connection  # type: ignore[import-not-found]

logger = logging.getLogger(__name__)


class ConnectionPoolMonitor:
    """Monitors and logs database connection pool status."""

    def __init__(self, interval: int = 5):
        """
        Initialize the connection pool monitor.

        Args:
            interval: Time in seconds between status checks
        """
        self.interval = interval
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

    def _log_pool_status(self):
        """Log the current connection pool status."""
        try:
            # Ensure connection is established (lazy connection)
            # connection.ensure_connection()

            # Try to access the pool from the database wrapper
            pool = getattr(connection, "pool", None)

            if pool:
                # For psycopg_pool.ConnectionPool
                # Get available connections count
                available = len(pool._pool) if hasattr(pool, "_pool") else "unknown"

                logger.info(
                    f"Connection Pool Status - "
                    f"Open: {pool._nconns}, "
                    f"Available: {available}, "
                    f"Min: {pool.min_size}, "
                    f"Max: {pool.max_size}"
                )
            else:
                logger.info("Connection pool object not accessible")
        except Exception as e:
            logger.error(f"Error getting connection pool status: {e}")

    def _monitor_loop(self):
        """Main monitoring loop."""
        logger.info(f"Connection pool monitoring started (interval: {self.interval}s)")
        while not self._stop_event.is_set():
            self._log_pool_status()
            self._stop_event.wait(self.interval)
        logger.info("Connection pool monitoring stopped")

    def start(self):
        """Start the monitoring thread."""
        if self._thread is not None and self._thread.is_alive():
            logger.warning("Connection pool monitor is already running")
            return

        self._stop_event.clear()
        self._thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._thread.start()

    def stop(self):
        """Stop the monitoring thread."""
        if self._thread is None or not self._thread.is_alive():
            logger.warning("Connection pool monitor is not running")
            return

        self._stop_event.set()
        self._thread.join(timeout=self.interval + 1)


class _MonitorSingleton:
    """Singleton wrapper for ConnectionPoolMonitor to avoid global state."""

    def __init__(self):
        self._monitor: ConnectionPoolMonitor | None = None

    def start(self, interval: int = 5):
        """Start the connection pool monitor."""
        if self._monitor is None:
            self._monitor = ConnectionPoolMonitor(interval=interval)
        self._monitor.start()

    def stop(self):
        """Stop the connection pool monitor."""
        if self._monitor is not None:
            self._monitor.stop()


# Module-level singleton instance
_singleton = _MonitorSingleton()


def start_connection_monitor(interval: int = 5):
    """
    Start the global connection pool monitor.

    Args:
        interval: Time in seconds between status checks
    """
    _singleton.start(interval=interval)


def stop_connection_monitor():
    """Stop the global connection pool monitor."""
    _singleton.stop()
