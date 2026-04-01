# Apache Airflow Standalone

Ready-to-deploy Airflow 3.1.8 with local `uv` support.

## Quick Start

### Docker (Recommended)
```bash
docker-compose up --build
```
Open http://localhost:8080

### Local Development (uv)
```bash
uv sync              # Install dependencies
uv sync --extra dev  # With dev tools
make sync-requirements  # Update requirements.txt for Docker
```

## Admin Password

Check container logs:
```bash
docker-compose logs airflow-standalone
```
Look for: `Simple auth manager | Password for user 'admin': ...`

## Commands

```bash
make install          # Install dependencies
make install-dev      # Install with dev tools
make sync-requirements  # Sync requirements.txt
make clean            # Clean cache
```

## Structure

```
dags/       - Your DAG files
logs/       - Task execution logs
plugins/    - Custom operators/hooks
config/     - Airflow configs
pyproject.toml  - Local deps (uv)
requirements.txt - Docker deps (auto-generated)
```

## Notes

- Docker uses `requirements.txt` (from `pyproject.toml`)
- Local uses `uv` with `pyproject.toml`
- `.uv/` is git-ignored

For Zeabur deployment, add PostgreSQL and set:
- `AIRFLOW__DATABASE__SQL_ALCHEMY_CONN`
- `AIRFLOW__CORE__EXECUTOR=LocalExecutor`
- `AIRFLOW__CORE__LOAD_EXAMPLES=False`