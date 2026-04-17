FROM apache/airflow:2.7.1

USER root

# 1. Installation des outils de compilation système (nécessaires pour certains paquets Python)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    python3-dev \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# 2. Création des dossiers de travail avec les bonnes permissions
RUN mkdir -p /opt/airflow/build /opt/airflow/data/raw /opt/airflow/scripts
RUN chown -R airflow:root /opt/airflow/build /opt/airflow/data/raw /opt/airflow/scripts

USER airflow

# 3. Installation des bibliothèques Python via PIP (C'est ici que ça se passe !)
# On installe tout d'un coup sans avoir besoin de fichier reqs.txt
RUN pip install --no-cache-dir \
    datasets \
    transformers \
    mysql-connector-python \
    pymongo \
    boto3 \
    pandas \
    tqdm \
    torch

# 4. Copie de tes scripts dans l'image (optionnel si tu utilises les volumes, mais plus sûr)
COPY build/*.py /opt/airflow/build/
COPY src/*.py /opt/airflow/scripts/