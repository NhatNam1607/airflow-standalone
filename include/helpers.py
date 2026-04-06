import logging


def say_hello(name: str) -> str:
    """
    A simple helper function that returns a greeting.
    This demonstrates separating logic into the 'include' directory.
    """
    message = f"Hello, {name}! Welcome to the professional Airflow environment."
    logging.info(message)
    return message
