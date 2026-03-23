from airflow.plugins_manager import AirflowPlugin

class SamplePlugin(AirflowPlugin):
    name = "sample_plugin"
    # A sample plugin that does nothing but demonstrate the structure
    operators = []
    sensors = []
    hooks = []
    executors = []
    macros = []
    admin_views = []
    flask_blueprints = []
    menu_links = []
