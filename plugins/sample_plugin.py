"""
Sample Airflow Plugin demonstrating custom operator creation.

This plugin provides:
- HelloWorldOperator: A simple BashOperator wrapper with enhanced logging
- CustomPythonOperator: A PythonOperator with error handling and XCom push patterns

Usage in DAGs:
    from plugins.sample_plugin import HelloWorldOperator
    task = HelloWorldOperator(task_id="say_hello", message="Hello from custom operator!")
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from airflow.decorators import task as task_decorator
from airflow.exceptions import AirflowException
from airflow.models import BaseOperator, BaseSensorOperator
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator
from airflow.plugins_manager import AirflowPlugin
from airflow.utils.decorators import apply_defaults

logger = logging.getLogger(__name__)


# ------------------------------
# Custom Operators
# ------------------------------
class HelloWorldOperator(BashOperator):
    """
    Custom operator that prints a hello world message with metadata.

    Inherits from BashOperator for simplicity, but demonstrates:
    - Custom docstring
    - Parameter validation
    - Enhanced logging
    - Template fields for dynamic values

    Args:
        message: The message to print (can be templated)
        **kwargs: Additional arguments passed to BashOperator
    """

    template_fields = ("message",)  # Enable Jinja templating

    @apply_defaults
    def __init__(
        self,
        *,
        message: str = "Hello World from Custom Operator!",
        **kwargs: Any,
    ) -> None:
        # Validate input
        if not message or not isinstance(message, str):
            raise AirflowException("message must be a non-empty string")

        # Build bash command
        bash_command = f'echo "{message} | DAG: {{{{ dag.dag_id }}}} | Task: {{{{ task.task_id }}}} | Execution: {{{{ ts }}}}"'

        super().__init__(bash_command=bash_command, **kwargs)

        logger.info("HelloWorldOperator initialized with message: %s", message)


class CustomPythonOperator(PythonOperator):
    """
    Enhanced PythonOperator with better error handling and XCom push patterns.

    Demonstrates:
    - Custom return value handling
    - Automatic XCom push
    - Error context logging
    """

    def __init__(self, **kwargs: Any) -> None:
        # Enable XCom push by default
        kwargs.setdefault("do_xcom_push", True)
        super().__init__(**kwargs)

    def execute(self, context: Dict[str, Any]) -> Any:
        """
        Execute the callable and handle errors with rich context.

        Args:
            context: Airflow context dictionary

        Returns:
            Result from the Python callable

        Raises:
            AirflowException: If the callable fails
        """
        try:
            logger.info("Executing CustomPythonOperator: %s", self.task_id)
            result = super().execute(context)
            logger.info("CustomPythonOperator succeeded: %s", self.task_id)
            return result
        except Exception as e:
            logger.error(
                "CustomPythonOperator failed: %s | Error: %s | Context: %s",
                self.task_id,
                str(e),
                context.get("task_instance", {}).get("try_number", "N/A"),
            )
            raise AirflowException(f"Task {self.task_id} failed: {e}") from e


# ------------------------------
# Example Sensor (Optional)
# ------------------------------
class FilePresentSensor(BaseSensorOperator):
    """
    Sensor that waits for a file to exist in the filesystem.

    Example:
        sensor = FilePresentSensor(
            task_id="wait_for_file",
            filepath="/path/to/file.txt",
            poke_interval=30,
            timeout=60 * 10,
        )
    """

    template_fields = ("filepath",)

    @apply_defaults
    def __init__(
        self,
        *,
        filepath: str,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.filepath = filepath

    def poke(self, context: Dict[str, Any]) -> bool:
        import os

        exists = os.path.exists(self.filepath)
        logger.debug("Checking file: %s | Exists: %s", self.filepath, exists)
        return exists


# ------------------------------
# Example Hook (Optional)
# ------------------------------
class ExampleHook:
    """
    Example custom hook for external API integration.

    Demonstrates hook structure for integrating with APIs, databases, etc.
    """

    def __init__(self, api_key: str, base_url: str = "https://api.example.com") -> None:
        self.api_key = api_key
        self.base_url = base_url
        logger.info("ExampleHook initialized for %s", base_url)

    def get_data(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Fetch data from API endpoint.

        Args:
            endpoint: API endpoint path
            params: Query parameters

        Returns:
            JSON response as dictionary

        Raises:
            AirflowException: If API request fails
        """
        import requests

        url = f"{self.base_url.rstrip('/')}/{endpoint.lstrip('/')}"
        headers = {"Authorization": f"Bearer {self.api_key}"}

        try:
            response = requests.get(url, headers=headers, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            raise AirflowException(f"API request failed: {e}") from e


# ------------------------------
# Plugin Definition
# ------------------------------
class SamplePlugin(AirflowPlugin):
    """
    Sample Airflow Plugin for sandalone project.

    Provides custom operators and hooks for common data engineering tasks.
    """

    name = "sample_plugin"
    version = "1.0.0"
    description = "Sample plugin demonstrating custom operators and hooks"

    operators = [
        HelloWorldOperator,
        CustomPythonOperator,
        FilePresentSensor,
    ]
    sensors = [
        FilePresentSensor,
    ]
    hooks = [
        ExampleHook,
    ]
    executors = []
    macros = []
    admin_views = []
    flask_blueprints = []
    menu_links = []

