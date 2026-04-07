"""
Unit tests for custom operators in sample_plugin.

Test coverage:
- HelloWorldOperator initialization and execution
- CustomPythonOperator error handling
- FilePresentSensor functionality
- ExampleHook API interactions (mocked)
"""

import os
import tempfile
from unittest import mock

import pytest
from airflow.exceptions import AirflowException
from airflow.models import DagRun, TaskInstance
from airflow.utils import timezone

from plugins.sample_plugin import (
    CustomPythonOperator,
    ExampleHook,
    FilePresentSensor,
    HelloWorldOperator,
)


# ------------------------------
# HelloWorldOperator Tests
# ------------------------------
class TestHelloWorldOperator:
    """Tests for HelloWorldOperator."""

    def test_init_with_default_message(self) -> None:
        """Test initialization with default message."""
        op = HelloWorldOperator(task_id="test_hello")
        assert op.bash_command is not None
        assert "Hello World from Custom Operator!" in op.bash_command

    def test_init_with_custom_message(self) -> None:
        """Test initialization with custom message."""
        op = HelloWorldOperator(task_id="test_hello", message="Custom hello")
        assert "Custom hello" in op.bash_command

    def test_message_templating_enabled(self) -> None:
        """Test that message field is templatable."""
        assert "message" in HelloWorldOperator.template_fields

    def test_invalid_message_raises(self) -> None:
        """Test that empty or non-string message raises error."""
        with pytest.raises(AirflowException):
            HelloWorldOperator(task_id="test_hello", message="")
        with pytest.raises(AirflowException):
            HelloWorldOperator(task_id="test_hello", message=123)

    def test_bash_command_includes_dag_and_task_context(self) -> None:
        """Test that bash command includes Jinja templates for DAG context."""
        op = HelloWorldOperator(task_id="test_hello")
        assert "{{ dag.dag_id }}" in op.bash_command
        assert "{{ task.task_id }}" in op.bash_command
        assert "{{ ts }}" in op.bash_command


# ------------------------------
# CustomPythonOperator Tests
# ------------------------------
class TestCustomPythonOperator:
    """Tests for CustomPythonOperator."""

    def test_xcom_push_enabled_by_default(self) -> None:
        """Test that do_xcom_push is True by default."""
        op = CustomPythonOperator(task_id="test_python", python_callable=lambda: "result")
        assert op.do_xcom_push is True

    def test_execute_successful_returns_result(self) -> None:
        """Test successful execution returns callable result."""
        op = CustomPythonOperator(task_id="test_python", python_callable=lambda: "success")
        result = op.execute({})
        assert result == "success"

    def test_execute_failure_raises_airflow_exception(self) -> None:
        """Test that exceptions are wrapped in AirflowException."""
        def failing_callable():
            raise ValueError("Test error")

        op = CustomPythonOperator(task_id="test_python", python_callable=failing_callable)
        with pytest.raises(AirflowException) as exc_info:
            op.execute({})
        assert "Test error" in str(exc_info.value)

    def test_execute_logs_success(self, caplog) -> None:
        """Test that successful execution logs info."""
        op = CustomPythonOperator(task_id="test_python", python_callable=lambda: "done")
        op.execute({})
        assert "CustomPythonOperator succeeded" in caplog.text

    def test_execute_logs_failure(self, caplog) -> None:
        """Test that failed execution logs error."""
        def failing_callable():
            raise RuntimeError("Oops")

        op = CustomPythonOperator(task_id="test_python", python_callable=failing_callable)
        with pytest.raises(AirflowException):
            op.execute({})
        assert "CustomPythonOperator failed" in caplog.text


# ------------------------------
# FilePresentSensor Tests
# ------------------------------
class TestFilePresentSensor:
    """Tests for FilePresentSensor."""

    def test_poke_file_exists(self) -> None:
        """Test poke returns True when file exists."""
        with tempfile.NamedTemporaryFile(delete=False) as f:
            temp_path = f.name
        try:
            sensor = FilePresentSensor(task_id="wait_file", filepath=temp_path)
            context = {}
            assert sensor.poke(context) is True
        finally:
            os.unlink(temp_path)

    def test_poke_file_not_exists(self) -> None:
        """Test poke returns False when file does not exist."""
        sensor = FilePresentSensor(task_id="wait_file", filepath="/nonexistent/file.txt")
        context = {}
        assert sensor.poke(context) is False

    def test_filepath_templating_enabled(self) -> None:
        """Test that filepath field is templatable."""
        assert "filepath" in FilePresentSensor.template_fields

    def test_poke_uses_context(self) -> None:
        """Test that poke method can use context if needed."""
        with tempfile.NamedTemporaryFile(delete=False) as f:
            temp_path = f.name
        try:
            sensor = FilePresentSensor(task_id="wait_file", filepath=temp_path)
            context = {"test": "value"}
            result = sensor.poke(context)
            assert result is True
        finally:
            os.unlink(temp_path)


# ------------------------------
# ExampleHook Tests
# ------------------------------
class TestExampleHook:
    """Tests for ExampleHook."""

    @mock.patch("plugins.sample_plugin.requests")
    def test_get_data_success(self, mock_requests) -> None:
        """Test successful API call returns JSON."""
        mock_response = mock.Mock()
        mock_response.json.return_value = {"key": "value"}
        mock_response.raise_for_status.return_value = None
        mock_requests.get.return_value = mock_response

        hook = ExampleHook(api_key="test_key", base_url="https://api.test.com")
        result = hook.get_data("endpoint", params={"foo": "bar"})

        assert result == {"key": "value"}
        mock_requests.get.assert_called_once_with(
            "https://api.test.com/endpoint",
            headers={"Authorization": "Bearer test_key"},
            params={"foo": "bar"},
            timeout=30,
        )

    @mock.patch("plugins.sample_plugin.requests")
    def test_get_data_request_exception_raises(self, mock_requests) -> None:
        """Test that request exceptions are wrapped in AirflowException."""
        mock_requests.get.side_effect = Exception("Network error")

        hook = ExampleHook(api_key="test_key")
        with pytest.raises(AirflowException) as exc_info:
            hook.get_data("endpoint")
        assert "API request failed" in str(exc_info.value)

    def test_init_with_default_base_url(self) -> None:
        """Test initialization uses default base URL."""
        hook = ExampleHook(api_key="key")
        assert hook.base_url == "https://api.example.com"

    def test_init_with_custom_base_url(self) -> None:
        """Test initialization with custom base URL."""
        hook = ExampleHook(api_key="key", base_url="https://custom.api.com")
        assert hook.base_url == "https://custom.api.com"
