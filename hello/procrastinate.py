import logging

import procrastinate

logger = logging.getLogger(__name__)


def on_app_ready(app: procrastinate.App):
    @app.task
    def logger_task():
        logger.info("Logger task executed")

    @app.periodic(cron="* * * * *")
    @app.task
    async def scheduler_task(timestamp):
        logger.info("Scheduler task executed")
        await logger_task.defer_async()
