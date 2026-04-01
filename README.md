# Quick Start: Deploying Airflow Standalone to Zeabur

This project is configured out-of-the-box to run Apache Airflow in **Standalone** mode and easily deploy it to **Zeabur**. While standalone mode uses SQLite (great for testing/PoC), deploying to the cloud requires consideration for data persistence.

## 📂 Directory Structure
- `dags/`: Contains your Python scripts defining Workflows/DAGs.
- `logs/`: Contains logs from Airflow task executions.
- `plugins/`: Contains custom hooks, operators, and macros.
- `config/`: Contains additional Airflow configuration files.
- `requirements.txt`: Python libraries needed for your DAGs.
- `Dockerfile`: The build image definition, defaults to running `airflow standalone`.
- `zeabur.json`: Instructs Zeabur to expose port `8080`.
- `docker-compose.yml`: For easy local testing using Docker.

---

## 🚀 How to Deploy to Zeabur

### Production Configuration (Very Important)
Currently, `airflow standalone` relies on **SQLite** as the default database. When your app restarts on Zeabur, the SQLite DB might be wiped, leading to lost config and DAG history. To fix this securely on Production, follow these steps on Zeabur:

1. Create a **PostgreSQL** Service in your Zeabur project.
2. Add the following **Environment Variables** to your Airflow Service on Zeabur:
    - `AIRFLOW__DATABASE__SQL_ALCHEMY_CONN`: The PostgreSQL connection URL. Format: `postgresql+psycopg2://<user>:<password>@<host>:<port>/<db_name>` (Get this from the PostgreSQL service).
    - `AIRFLOW__CORE__EXECUTOR`: `LocalExecutor` (Recommended over the SQLite-only SequentialExecutor).
    - `AIRFLOW__CORE__LOAD_EXAMPLES`: `False` (To disable example DAGs).

### Push to GitHub and Deploy
1. Initialize Git and link it to your GitHub repository:
   ```bash
   git init
   git add .
   git commit -m "Init Airflow Standalone for Zeabur"
   git branch -M main
   # Replace the URL below with your actual repository
   git remote add origin https://github.com/your-username/airflow-standalone.git
   git push -u origin main
   ```
2. Log into the [Zeabur Dashboard](https://dash.zeabur.com).
3. Create a new **Project**.
4. Select **Deploy New Service** -> **Git** -> Find your pushed repository.
5. Deploy! Zeabur will automatically detect the `Dockerfile`, build the image, and boot the application exposing port `8080` (configured via `zeabur.json`).

### Retrieving the Admin Password

When running `airflow standalone`, Airflow 3 automatically generates a secure, random password for the `admin` user to ensure security out-of-the-box.

#### Method 1: Check Container Logs (Recommended)

View the logs from the running container:
```bash
docker-compose logs airflow-standalone
```

Look for a line similar to:
```
airflow-standalone  | Simple auth manager | Password for user 'admin': <your-password>
```

Copy that password and log in at `http://localhost:8080`.

You can also follow logs in real-time:
```bash
docker-compose logs -f airflow-standalone
```

#### Method 2: Access the Web UI Directly

When you first access `http://localhost:8080`, the login page may display the password in a notification banner (if Airflow is configured to show it).

#### Method 3: Check Specific Log Files

If you need to retrieve the password later, check the scheduler logs:
```bash
# Inside container
docker-compose exec airflow-standalone cat /opt/airflow/logs/scheduler/latest/airflow-scheduler.log | grep "Password for user"

# Or from host (if you mount logs volume)
cat ./logs/scheduler/latest/airflow-scheduler.log 2>/dev/null | grep "Password for user" || echo "Log file not found"
```

**Note**: The password is only generated on first initialization. If you reset the database (by deleting volumes), a new password will be generated.

#### Resetting Password

If you've lost the password, you can reset it by recreating the database:
```bash
# Stop and remove containers and volumes
docker-compose down -v

# Start fresh - new password will be generated
docker-compose up --build
```

---

## 💻 Running Locally

### Option 1: Using Docker Compose (Recommended for Testing)
To test if everything is working stably before pushing to Zeabur, use Docker Compose:
```bash
docker-compose up --build
```
Then navigate to: [http://localhost:8080](http://localhost:8080) with the `admin` account (check the terminal logs for the password).

### Option 2: Using uv (Local Development Only)
We use `uv` as the Python package manager for local development. Docker and production environments still use `requirements.txt`.

#### Prerequisites
- Install `uv` on your machine: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Ensure you have Python 3.9+ installed

#### Setup & Run
1. Create virtual environment and install dependencies:
   ```bash
   uv sync          # Install only production deps
   uv sync --extra dev  # Install with dev dependencies (ruff, mypy)
   ```

2. Or use Make commands:
   ```bash
   make install      # Install production dependencies
   make install-dev  # Install with development dependencies
   ```

3. Generate `requirements.txt` for Docker (if you update dependencies in `pyproject.toml`):
   ```bash
   make sync-requirements
   ```

**Important**: The `requirements.txt` file is automatically generated from `pyproject.toml` and is used by Docker. Always run `make sync-requirements` after modifying dependencies to keep Docker in sync.

#### Available Make Commands
- `make install` - Install project dependencies
- `make install-dev` - Install with dev dependencies (linting, typing)
- `make sync-requirements` - Generate requirements.txt for Docker
- `make clean` - Clean cache and build artifacts
- `make help` - Show all available commands

#### Notes
- Docker builds always use `requirements.txt` (not `pyproject.toml`)
- The `.uv/` folder is git-ignored (virtual environment managed by uv)
- For production/deployment, the Docker image remains unchanged from the original workflow
