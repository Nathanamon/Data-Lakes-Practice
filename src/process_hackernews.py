import boto3
import json
from elasticsearch import Elasticsearch
import datetime

# 1. Connexion à notre faux S3 (LocalStack) - Exactement comme dans l'exo 2
s3_client = boto3.client(
    's3',
    endpoint_url='http://localstack:4566',
    aws_access_key_id='test',
    aws_secret_access_key='test',
    region_name='us-east-1'
)

bucket_name = 'raw'
file_name = 'hackernews_raw_data.json'

print(f"Téléchargement de {file_name} depuis le bucket '{bucket_name}'...")

try:
    # 2. Demande du fichier à LocalStack
    response = s3_client.get_object(Bucket=bucket_name, Key=file_name)
    
    # 3. Lecture du contenu "brut" (le texte envoyé par le réseau)
    file_content = response['Body'].read().decode('utf-8')
    
    # 4. Transformation du texte JSON en une vraie liste Python
    articles_bruts = json.loads(file_content)
    
    print(f"Succès ! {len(articles_bruts)} articles ont été chargés en mémoire.")
    print("Début du traitement des données...")

    articles_propres = []
    
    for article in articles_bruts:
        # 1. Gestion de la date : conversion de UNIX (secondes) vers ISO 8601 (Texte)
        unix_time = article.get('time')
        iso_time = None
        if unix_time:
            # Transforme 1700000000 en "2023-11-14T22:13:20"
            iso_time = datetime.datetime.fromtimestamp(unix_time, datetime.timezone.utc).isoformat()
            
        # 2. Création du dictionnaire propre avec .get() pour éviter les erreurs 
        # si un article n'a pas d'URL ou de score
        article_nettoye = {
            "id": article.get('id'),
            "title": article.get('title'),
            "url": article.get('url', ''), 
            "score": article.get('score', 0),
            "timestamp": iso_time
        }
        
        articles_propres.append(article_nettoye)

    print(f"Nettoyage terminé ! {len(articles_propres)} articles sont prêts pour Elasticsearch.")
    print("Connexion à Elasticsearch...")
    # 1. On se connecte au conteneur Elasticsearch (le port 9200)
    es = Elasticsearch("http://elasticsearch:9200")
    
    # 2. On vérifie que la connexion fonctionne
    if es.ping():
        print("Connecté à Elasticsearch avec succès !")
        
        # 3. On envoie chaque article un par un dans l'index "hackernews"
        compteur = 0
        for article in articles_propres:
            try:
                # La méthode .index() insère un document
                es.index(index="hackernews", id=article['id'], document=article)
                compteur += 1
            except Exception as e:
                print(f"Erreur lors de l'insertion de l'article {article['id']}: {e}")
                
        print(f"Terminé ! {compteur} articles insérés dans l'index 'hackernews'.")
    else:
        print("Impossible de se connecter à Elasticsearch. Vérifie que le conteneur tourne.")

except Exception as e:
    print(f"Une erreur est survenue lors du téléchargement : {e}")

