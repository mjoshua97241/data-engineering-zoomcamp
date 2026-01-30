# First-time build can take up to 10 mins.
FROM apache/airflow:3.1.6

ENV AIRFLOW_HOME=/opt/airflow

# Install system packages as root
USER root
RUN apt-get update -qq && apt-get install -y vim curl tar

# Copy requirements first
COPY requirements.txt .

# Switch to airflow user for pip installs
USER airflow
# Use Airflow constraints to avoid dependency issues
RUN pip install --no-cache-dir \
    --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-3.1.6/constraints-3.11.txt" \
    -r requirements.txt


# Setup gcloud SDK
ARG CLOUD_SDK_VERSION=554.0.0
ENV GCLOUD_HOME=/home/google-cloud-sdk
ENV PATH="${GCLOUD_HOME}/bin/:${PATH}"

USER root
RUN DOWNLOAD_URL="https://dl.google.com/dl/cloudsdk/channels/rapid/downloads/google-cloud-sdk-${CLOUD_SDK_VERSION}-linux-x86_64.tar.gz" \
    && TMP_DIR="$(mktemp -d)" \
    && curl -fL "${DOWNLOAD_URL}" --output "${TMP_DIR}/google-cloud-sdk.tar.gz" \
    && mkdir -p "${GCLOUD_HOME}" \
    && tar xzf "${TMP_DIR}/google-cloud-sdk.tar.gz" -C "${GCLOUD_HOME}" --strip-components=1 \
    && "${GCLOUD_HOME}/install.sh" \
       --bash-completion=false \
       --path-update=false \
       --usage-reporting=false \
       --quiet \
    && rm -rf "${TMP_DIR}" \
    && gcloud --version

# Set working directory
WORKDIR $AIRFLOW_HOME

# Copy scripts and make executable
COPY scripts scripts
RUN chmod +x scripts

# Switch back to airflow user for runtime
USER airflow