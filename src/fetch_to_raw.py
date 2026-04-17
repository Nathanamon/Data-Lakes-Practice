import requests
import boto3
import json
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--limit", "-l", type=int, required=True)
base_url = "https://hacker-news.firebaseio.com"

res_actualite = requests.get(base_url + "/v0/topstories.json")

args = parser.parse_args()
limit = args.limit

all_ids = res_actualite.json()
ids_to_fetch = all_ids[:limit]

print(f"Fetching {limit} actualités...")

article_data = []
for article_id in ids_to_fetch:
    url = base_url + f"/v0/item/{article_id}.json"
    res_article = requests.get(url)
    article = res_article.json()
    article_data.append(article)

print(f"{len(article_data)} articles récupérés avec succès !")

# 3. Sauvegarde dans le Data Lake (Raw Zone)

# Configuration de la connexion à LocalStack
s3_client = boto3.client(
    's3', 
    endpoint_url='http://localstack:4566',
    aws_access_key_id='test',       # Faux identifiant
    aws_secret_access_key='test',   # Faux mot de passe
    region_name='us-east-1'         # Région par défaut
)
bucket_name = 'raw'

# 1. On essaie de créer le bucket (s'il existe déjà, boto3 fera une erreur qu'on ignore)
try:
    s3_client.create_bucket(Bucket=bucket_name)
    print(f"Bucket '{bucket_name}' vérifié/créé.")
except Exception as e:
    pass # Le bucket existe déjà, on continue

# 2. On transforme notre liste Python en vrai texte JSON
json_content = json.dumps(article_data)

# 3. On envoie le fichier dans le bucket
file_name = 'hackernews_raw_data.json'
s3_client.put_object(
    Bucket=bucket_name,
    Key=file_name,
    Body=json_content
)

print(f"Les données ont été sauvegardées dans S3 (Bucket: {bucket_name}, Fichier: {file_name})")