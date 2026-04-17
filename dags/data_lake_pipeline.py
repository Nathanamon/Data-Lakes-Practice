from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import boto3

# 1. On indique à Airflow où trouver tes scripts du TP3
sys.path.append('/opt/airflow/build')
sys.path.append('/opt/airflow/scripts')

# 2. On importe tes propres fichiers Python !
import unpack_to_raw
import preprocess_to_staging
import process_to_curated

# --- DÉFINITION DES TÂCHES ---

def extract_data():
    print("Étape 1 : Téléchargement et envoi vers Raw (LocalStack S3)")
    endpoint = 'http://localstack:4566'
    
    # Sécurité : On s'assure que le bucket 'raw' existe dans LocalStack
    s3_client = boto3.client('s3', endpoint_url=endpoint)
    try:
        s3_client.create_bucket(Bucket='raw')
        print("Bucket 'raw' créé/vérifié avec succès.")
    except Exception as e:
        print("Note sur le bucket :", e)
        
    # On utilise tes fonctions du TP3
    unpack_to_raw.download_wikitext('/tmp/data/raw')
    unpack_to_raw.combine_and_upload('/tmp/data/raw', endpoint)

def transform_data():
    print("Étape 2 : Nettoyage et envoi vers MySQL (Staging)")
    
    # On récupère les données de S3
    content = preprocess_to_staging.get_data_from_raw('http://localstack:4566', 'raw')
    
    if content:
        # On nettoie
        df = preprocess_to_staging.clean_data(content)
        
        # On se connecte au conteneur MySQL (hôte = 'mysql')
        conn = preprocess_to_staging.create_mysql_connection('mysql', 'root', 'root', 'staging')
        
        if conn:
            preprocess_to_staging.create_table(conn)
            preprocess_to_staging.insert_data(conn, df)
            preprocess_to_staging.validate_data(conn)
            conn.close()

def load_data():
    print("Étape 3 : Tokenisation et envoi vers MongoDB (Curated)")
    
    # On récupère depuis MySQL
    df = process_to_curated.get_mysql_data('mysql', 'root', 'root', 'staging')
    
    if df is not None and not df.empty:
        from transformers import GPT2Tokenizer
        tokenizer = GPT2Tokenizer.from_pretrained('gpt2')
        
        # Tokenisation
        tokenized = process_to_curated.tokenize_texts(df['text'].tolist(), tokenizer)
        
        # Préparation et envoi vers le conteneur MongoDB
        docs = process_to_curated.prepare_mongodb_documents(df, tokenized)
        process_to_curated.insert_to_mongodb(docs, 'mongodb://mongodb:27017/')


# --- CONFIGURATION DU DAG ---

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'retries': 1,
    'retry_delay': timedelta(minutes=1),
}

with DAG(
    'data_lake_pipeline',
    default_args=default_args,
    description='Pipeline ETL final du TP4',
    schedule_interval=timedelta(days=1),
    catchup=False
) as dag:

    extract_task = PythonOperator(
        task_id='extract_data',
        python_callable=extract_data
    )

    transform_task = PythonOperator(
        task_id='transform_data',
        python_callable=transform_data
    )

    load_task = PythonOperator(
        task_id='load_data',
        python_callable=load_data
    )

    # L'ordre d'exécution !
    extract_task >> transform_task >> load_task