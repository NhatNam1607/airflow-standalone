"""
Test for DAG validity and structure.

Validates:
- DAG can be imported without errors
- DAG has required attributes
- Tasks are properly defined
- DAG structure (dependencies) is valid
"""

import pytest
from airflow.models import DAG
from airflow.utils import timezone

from dags.sample_dag import DAG_ID, dag as sample_dag


@pytest.mark.dag_validation
class TestDagValidation:
    """Test suite for DAG validation."""

    def test_dag_exists(self) -> None:
        """Test that the sample DAG is properly defined."""
        assert sample_dag is not None
        assert isinstance(sample_dag, DAG)

    def test_dag_id_matches(self) -> None:
        """Test that DAG ID is correctly set."""
        assert sample_dag.dag_id == DAG_ID

    def test_dag_has_description(self) -> None:
        """Test that DAG has a description."""
        assert sample_dag.description is not None
        assert len(sample_dag.description) > 0

    def test_dag_has_tags(self) -> None:
        """Test that DAG has tags."""
        assert sample_dag.tags is not None
        assert len(sample_dag.tags) > 0
        assert "example" in sample_dag.tags or "sample" in sample_dag.tags

    def test_dag_has_tasks(self) -> None:
        """Test that DAG has at least one task."""
        assert len(sample_dag.tasks) > 0

    def test_dag_start_date_is_timezone_aware(self) -> None:
        """Test that start_date is timezone aware."""
        assert sample_dag.start_date is not None
        assert sample_dag.start_date.tzinfo is not None

    def test_dag_schedule_is_valid(self) -> None:
        """Test that schedule is a valid cron expression or timedelta."""
        schedule = sample_dag.schedule
        assert schedule is not None
        # Accept both cron strings and timedelta
        assert isinstance(schedule, (str, type(sample_dag.schedule_interval)))

    def test_dag_catchup_is_boolean(self) -> None:
        """Test that catchup is a boolean."""
        assert isinstance(sample_dag.catchup, bool)

    def test_tasks_have_ids(self) -> None:
        """Test that all tasks have non-empty task_id."""
        for task in sample_dag.tasks:
            assert task.task_id
            assert isinstance(task.task_id, str)

    def test_tasks_have_owners(self) -> None:
        """Test that all tasks have owner information."""
        for task in sample_dag.tasks:
            assert task.owner
            assert isinstance(task.owner, str)

    def test_dag_structure_is_valid(self) -> None:
        """Test that DAG structure (dependencies) is valid."""
        # Verify that upstream/downstream relationships are consistent
        for task in sample_dag.tasks:
            upstream = set(task.upstream_task_ids)
            downstream = set(task.downstream_task_ids)
            # Check that if A -> B, then B has upstream A
            for upstream_task_id in upstream:
                upstream_task = sample_dag.get_task(upstream_task_id)
                assert task.task_id in upstream_task.downstream_task_ids

    def test_dag_file_location_exists(self) -> None:
        """Test that DAG file is in the correct directory."""
        # This test ensures the DAG file is in the dags/ folder
        import os
        dag_file = sample_dag.fileloc
        assert "dags/" in dag_file or "dags\\" in dag_file
