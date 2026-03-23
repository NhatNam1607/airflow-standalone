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

You can retrieve it by looking into the console logs (either on Zeabur Dashboard or your local Terminal). Look for an output line resembling the following:
> `Simple auth manager | Password for user 'admin': <password>`

Copy that password to log in at `http://localhost:8080`.

---

## 💻 Running Locally
To test if everything is working stably before pushing to Zeabur, use Docker Compose:
```bash
docker-compose up --build
```
Then navigate to: [http://localhost:8080](http://localhost:8080) with the `admin` account (check the terminal logs for the password).
