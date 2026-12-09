from src.utils.weaviate_client import get_weaviate_client

client = get_weaviate_client()
print("Weaviate ready:", client.is_ready())
