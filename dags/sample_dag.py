"""
Sample DAG demonstrating production-ready patterns for Apache Airflow 3.x.

This DAG serves as a template for building robust, maintainable data pipelines.
It includes:
- Type hints and docstrings
- Proper error handling and retries
- Timeouts and SLA monitoring
- Callback functions for notifications
- Configurable schedule and start_date

Deploy this DAG to demonstrate Airflow capabilities and validate your setup.
"""

from __future__ import annotations

from datetime import timedelta
from typing import NoReturn

from airflow import DAG
from airflow.callbacks import DagCallback, TaskCallback
from airflow.exceptions import AirflowException
from airflow.operators.bash import BashOperator
from airflow.utils.timezone import days_ago

# ------------------------------
# DAG-level Configuration
# ------------------------------
DAG_ID = "sample_hello_world"
DAG_DESCRIPTION = "Sample DAG demonstrating production-ready patterns"
DAG_TAGS = ["example", "sample", "tutorial"]
DAG_SCHEDULE = "0 6 * * *"  # Daily at 6 AM UTC
DAG_START_DATE = days_ago(1)  # 1 day ago from current date
DAG_CATCHUP = False  # Don't backfill historical runs
DAG_MAX_ACTIVE_RUNS = 1  # Only allow one active DAG run at a time
DAG_CONCURRENCY = 16  # Max concurrent task instances across DAG

# Default arguments applied to all tasks
# Note: For email notifications, set 'email' per task or use SMTP defaults
default_args = {
    "owner": "data-engineering",
    "depends_on_past": False,
    "email_on_failure": True,  # Requires SMTP configured and 'email' set
    "email_on_retry": True,    # Requires SMTP configured and 'email' set
    "retries": 3,
    "retry_delay": timedelta(minutes=5),
    "retry_exponential_backoff": True,
    "max_retry_delay": timedelta(hours=2),
    "execution_timeout": timedelta(minutes=30),  # Global timeout for all tasks
    "on_failure_callback": None,  # Set to function path if needed, e.g., 'plugins.sample_plugin.generic_failure_callback'
    "on_success_callback": None,  # Set to function path if needed
}


# ------------------------------
# Callback Functions (Optional)
# ------------------------------
def generic_failure_callback(context: dict) -> NoReturn:
    """
    Default failure callback for all tasks.

    Args:
        context: Airflow context dictionary with task instance info
    """
    task_instance = context.get("task_instance")
    dag_run = context.get("dag_run")
    error_msg = f"Task {task_instance} failed in DAG {dag_run.dag_id}"
    # Integrate with PagerDuty, Slack, Opsgenie, etc.
    raise AirflowException(error_msg)


# ------------------------------
# DAG Definition
# ------------------------------
with DAG(
    dag_id=DAG_ID,
    description=DAG_DESCRIPTION,
    tags=DAG_TAGS,
    schedule=DAG_SCHEDULE,
    start_date=DAG_START_DATE,
    catchup=DAG_CATCHUP,
    default_args=default_args,
    max_active_runs=DAG_MAX_ACTIVE_RUNS,
    concurrency=DAG_CONCURRENCY,
    doc_md=__doc__,  # Render docstring in Airflow UI
) as dag:
    # Task: Print Hello World
    task_hello = BashOperator(
        task_id="print_hello_world",
        bash_command='echo "Hello World from Apache Airflow! UTC: {{ ts }}"',
        # Task-specific overrides (optional)
        retries=2,  # Override default if needed
        execution_timeout=timedelta(minutes=10),  # Task-specific timeout
        # sla=timedelta(minutes=60),  # Uncomment to set SLA (Service Level Agreement)
        # on_failure_callback=generic_failure_callback,  # Custom failure handling
    )

    # Extend with more tasks here...
    # Example:
    # task_extract = PythonOperator(...)
    # task_transform = PythonOperator(...)
    # task_load = PythonOperator(...)
    #
    # task_hello >> task_extract >> task_transform >> task_load

