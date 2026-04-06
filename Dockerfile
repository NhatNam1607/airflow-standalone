FROM apache/airflow:3.1.8

# Use root user to install necessary system packages
USER root
RUN apt-get update \
  && apt-get install -y --no-install-recommends \
         build-essential \
  && apt-get autoremove -yqq --purge \
  && apt-get clean \
  && rm -rf /var/lib/apt/lists/*

# Switch back to the airflow user to install Python packages
USER airflow

COPY requirements.txt /requirements.txt
# Install additional Python dependencies (if any)
RUN pip install --no-cache-dir -r /requirements.txt

# Copy required directories into the container
COPY --chown=airflow:root dags/ /opt/airflow/dags/
COPY --chown=airflow:root plugins/ /opt/airflow/plugins/
COPY --chown=airflow:root config/ /opt/airflow/config/
COPY --chown=airflow:root include/ /opt/airflow/include/

ENV PYTHONPATH="/opt/airflow"

# Default command to run Airflow in standalone mode
CMD ["standalone"]