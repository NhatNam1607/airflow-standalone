from datetime import datetime, timedelta

from airflow.sdk import dag, task

from include.helpers import say_hello


@dag(
    dag_id="professional_hello_world",
    description="A modern TaskFlow API DAG with separated logic.",
    schedule=timedelta(days=1),
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=["professional", "demo"],
    default_args={
        "owner": "data_engineer",
        "retries": 2,
        "retry_delay": timedelta(minutes=5),
    },
)
def hello_world_dag():
    """
    Main DAG definition using TaskFlow API.
    """

    @task
    def get_user_name() -> str:
        """
        Simulate fetching a dynamic name.
        """
        return "Senior Engineer"

    @task
    def greet_user(name: str):
        """
        Greet the user using shared logic from the 'include' directory.
        """
        # Business logic is imported from include, not defined in the DAG
        greeting = say_hello(name)
        return greeting

    # Define the DAG flow using TaskFlow dependencies
    user_name = get_user_name()
    greet_user(user_name)


# Instantiate the DAG
hello_world_dag()
