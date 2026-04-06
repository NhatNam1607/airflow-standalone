import pytest
from airflow.models import DagBag


@pytest.fixture(scope="session")
def dagbag():
    """
    Load the DAGBag once for all tests in this session.
    """
    return DagBag(dag_folder="dags", include_examples=False)


def test_dag_loading(dagbag):
    """
    Test that all DAGs load successfully without errors.
    """
    assert len(dagbag.import_errors) == 0, f"DAG import errors: {dagbag.import_errors}"


def test_dag_present(dagbag):
    """
    Check if our specific professional DAG is present.
    """
    dag_id = "professional_hello_world"
    assert dag_id in dagbag.dags, f"DAG {dag_id} not found in DAGBag"


def test_dag_tags(dagbag):
    """
    Ensure the DAG has the correct tags.
    """
    dag = dagbag.get_dag("professional_hello_world")
    assert "professional" in dag.tags
    assert "demo" in dag.tags
