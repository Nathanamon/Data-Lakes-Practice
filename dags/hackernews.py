from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

# Configuration des arguments par défaut
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2026, 4, 17),
    'email_parsed': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=1),
}

# Définition du DAG
with DAG(
    'hackernews_pipeline',
    default_args=default_args,
    description='Pipeline ETL HackerNews vers Elasticsearch',
    schedule_interval='*/5 * * * *',  # Exécution toutes les 5 minutes [cite: 72]
    catchup=False
) as dag:

    # 1. Extraction des données brutes vers S3 (LocalStack)
    extract_task = BashOperator(
        task_id='extract_from_api',
        bash_command='python3 /opt/airflow/scripts/fetch_to_raw.py --limit 50'
    )

    # 2. Transformation et indexation vers Elasticsearch
    process_task = BashOperator(
        task_id='process_and_index',
        bash_command='python3 /opt/airflow/scripts/process_hackernews.py'
    )

    # Définition de l'ordre d'exécution
    extract_task >> process_task