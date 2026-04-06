# Airflow Standalone - Professional Data Engineering Template

A clean, modular, and scalable Apache Airflow setup using modern best practices. This repository is designed for fast local development and seamless deployment to cloud platforms like Zeabur.

## 🚀 Key Features

- **Modern Airflow 3.0+ Ready**: Built on the latest stable version of Apache Airflow.
- **TaskFlow API**: Uses `@dag` and `@task` decorators for cleaner, more readable pipelines.
- **Modular Architecture**: Business logic is separated into the `include/` directory, keeping DAGs focused on orchestration.
- **`uv` Integration**: Lightning-fast dependency management and reproducible environments.
- **Quality Assured**: Built-in linting (`ruff`), type checking (`mypy`), and DAG integrity tests (`pytest`).
- **Dev-Friendly Makefile**: Standardized commands for common tasks.

## 📂 Project Structure

```text
├── dags/               # Airflow DAG definitions (Orchestration only)
├── include/            # Reusable business logic, helpers, and SQL templates
├── tests/              # DAG integrity and unit tests
├── plugins/            # Custom Airflow Plugins (if needed)
├── config/             # Airflow configuration and .gitkeep
├── Dockerfile          # Production-ready Docker image
├── Makefile            # Development workflow automation
└── pyproject.toml      # Modern Python dependency definition
```

## 🛠️ Getting Started

### Prerequisites

- [uv](https://github.com/astral-sh/uv) installed.
- Docker (optional, for containerized execution).

### Local Development Setup

1. **Install Dependencies**:
   ```bash
   make install-dev
   ```

2. **Run Linting & Tests**:
   ```bash
   make check
   ```

3. **Start Airflow Locally (Standalone)**:
   ```bash
   docker-compose up -d --build
   ```
   *Note: Airflow will be available at `http://localhost:8080`.*

### 🔐 Retrieving the Admin Password

Airflow `standalone` mode enforces strict security by generating a **random password** upon its first startup.

To find your auto-generated password, check the docker logs:
```bash
docker-compose logs airflow-standalone | grep -i password
```
Use username `admin` and the password from the output to log in to the UI.

> [!WARNING]  
> **Avoid using `docker-compose down -v`** unless you intend to completely wipe your database! 
> The `-v` flag deletes the Docker volumes. If you do this, Airflow will think it is a fresh install on the next run and **generate a completely new password**. To safely stop your local server while preserving your login, simply use `docker-compose down`.

## 🧑‍💻 Development Workflow

- **Adding Logic**: Place reusable functions or classes in `include/`.
- **Creating DAGs**: Use the TaskFlow API in the `dags/` folder. Import from `include` for complex logic.
- **Formatting Code**: Run `make format` before committing.
- **Verifying DAGs**: Run `make test` to ensure your DAGs are valid and loadable.

## 🚢 Deployment (Zeabur)

This project is pre-configured for Zeabur. When you push to your repository:
1. Zeabur will detect the `Dockerfile`.
2. It will build and run the `standalone` command.
3. Your DAGs in `dags/` will be automatically loaded.

---

*Maintained by the Data Engineering Team.*