# Apache Airflow Standalone

**Simple, production-ready Airflow 3.x deployment Docker Compose template.**

Starter project cho CI/CD, testing, và custom plugins sẵn sàng.

[![CI/CD](https://github.com/your-org/airflow-sandalone/workflows/CI/CD/badge.svg)](https://github.com/your-org/airflow-sandalone/actions)

---

## 🚀 Quick Start

### 1. Clone & Setup

```bash
git clone <your-repo-url>
cd airflow-sandalone

# Copy environment file
cp .env.example .env
```

### 2. Start Airflow

```bash
# Build image (lần đầu)
docker-compose build

# Start service
docker-compose up -d

# Initialize database (lần đầu)
docker-compose exec airflow-standalone airflow db init

# Create admin user
docker-compose exec airflow-standalone airflow users create \
  --username admin \
  --firstname Admin \
  --lastname User \
  --role Admin \
  --email admin@example.com
```

### 3. Access UI

Mở http://localhost:8080, đăng nhập với username/password vừa tạo.

### 4. Verify

```bash
# List DAGs
docker-compose exec airflow-standalone airflow dags list

# Test sample DAG
docker-compose exec airflow-standalone airflow dags test sample_hello_world_dag $(date +%Y-%m-%d)
```

---

## ⚙️ Configuration

### Environment Variables (.env)

File `.env` dựa trên `.env.example`. Các biến chính:

| Variable | Default | Mô tả |
|----------|---------|-------|
| `COMPOSE_PROJECT_NAME` | airflow-sandalone | Docker compose project name |
| `WEB_SERVER_PORT` | 8080 | Host port mapping |
| `AIRFLOW__CORE__EXECUTOR` | LocalExecutor | Executor type |
| `AIRFLOW__CORE__LOAD_EXAMPLES` | False | Load example DAGs? |
| `AIRFLOW__CORE__FERNET_KEY` | (auto) | Encryption key |
| `AIRFLOW__DATABASE__SQL_ALCHEMY_CONN` | SQLite | DB connection (PostgreSQL cho production) |
| `AIRFLOW__SMTP__*` | - | Email notifications (optional) |

**Fernet Key (production):**

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Set vào `.env` và giữ bí mật.

### Database

- **Local dev**: SQLite (default, không cần config)
- **Production**: PostgreSQL

```bash
AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=postgresql+psycopg2://user:pass@host:5432/airflow
```

---

## 📂 Adding DAGs

Đặt file DAG trong thư mục `dags/`. Xem `dags/sample_dag.py` làm mẫu best practices:

- ✅ Docstrings, type hints
- ✅ `days_ago(1)` start_date
- ✅ Cron schedule (`0 6 * * *`)
- ✅ Retries, timeout, SLA
- ✅ `max_active_runs=1`
- ✅ Task-level overrides

Import custom operators:

```python
from plugins.sample_plugin import HelloWorldOperator
```

---

## 📊 Monitoring & Logging

### Web UI
- URL: http://localhost:8080
- Features: DAG tree/graph view, logs, XCom, variables, connections

### Logs
```bash
# Host logs
tail -f logs/sample_hello_world_dag/task_print_hello_world/...

# Container logs
docker-compose logs -f airflow-standalone
```

---

## 🚢 Production Deployment

### 1. Prepare Production .env

```bash
AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=postgresql://...
AIRFLOW__CORE__FERNET_KEY=<generated_key>
AIRFLOW__CORE__LOAD_EXAMPLES=False
AIRFLOW__CORE__EXECUTOR=LocalExecutor
# Optional: SMTP settings
```

### 2. Deploy

```bash
docker-compose -f docker-compose.yml up -d
```

**Notes:**
- Use external PostgreSQL (not SQLite)
- Mount persistent volume cho `/opt/airflow/logs`
- Set resource limits (CPU/Memory) trong Docker/Zeabur
- Enable RBAC (`AIRFLOW__WEBSERVER__RBAC=True` – mặc định)
- Disable config expose (`AIRFLOW__WEBSERVER__EXPOSE_CONFIG=False` – mặc định)

---

## 🧪 Testing & CI/CD

### Run Tests Locally

```bash
# Install dev deps
pip install -r requirements-dev.txt

# Run pytest
pytest

# With coverage
pytest --cov=dags --cov=plugins --cov-report=html

# Validate DAGs only
pytest -m dag_validation
```

### Code Quality

```bash
black dags/ plugins/ tests/
isort dags/ plugins/ tests/
flake8 dags/ plugins/ tests/
mypy dags/ plugins/ tests/
```

### GitHub Actions

Pipeline tự động trên push/PR:
- Lint (Black, isort, flake8)
- Type check (mypy)
- Test (pytest + PostgreSQL)
- DAG validation
- Docker build (push to main)

---

## 📁 Project Structure

```
airflow-sandalone/
├── .github/workflows/ci-cd.yml  # CI/CD
├── .env.example                 # Env template
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt             # Custom dependencies (optional)
├── requirements-dev.txt         # Dev dependencies
├── pytest.ini
├── .coveragerc
├── config/                      # Optional Airflow config
│   └── .gitkeep
├── dags/                        # Your DAGs
│   └── sample_dag.py
├── plugins/                     # Custom plugins
│   └── sample_plugin.py
├── logs/                        # Airflow logs (persistent)
│   └── .gitkeep
├── tests/                       # Unit & DAG tests
│   ├── __init__.py
│   ├── test_dag_validation.py
│   └── test_sample_plugin.py
└── README.md
```

---

## 🐛 Troubleshooting

### DAG không hiển thị

```bash
# Check syntax
docker-compose exec airflow-standalone airflow dags show sample_hello_world_dag
# List all parsed DAGs
docker-compose exec airflow-standalone airflow dags list
# View logs
docker-compose logs airflow-standalone
```

### Database errors

```bash
# Verify connection
docker-compose exec airflow-standalone python -c "from airflow.settings import engine; engine.connect()"
```

### Port đã được dùng

Chỉnh `WEB_SERVER_PORT` trong `.env`, ví dụ `8081:8080`.

### Container không start

```bash
docker-compose logs airflow-standalone
docker-compose restart airflow-standalone
```

---

## 🔒 Security Checklist (Production)

- [ ] Set `FERNET_KEY` và backup
- [ ] Use PostgreSQL (not SQLite)
- [ ] `LOAD_EXAMPLES=False`
- [ ] Change admin password
- [ ] Enable RBAC (default)
- [ ] Disable config expose (default)
- [ ] Limit webserver access (firewall/VPN)
- [ ] Rotate logs regularly

---

## 📚 References

- [Airflow Docs](https://airflow.apache.org/docs/)
- [Standalone Mode](https://airflow.apache.org/docs/apache-airflow/stable/start/standalone.html)
- [DAG Best Practices](https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html)

---

**Happy data engineering!**
