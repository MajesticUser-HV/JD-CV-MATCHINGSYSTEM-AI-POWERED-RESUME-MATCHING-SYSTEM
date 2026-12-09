from src.utils.weaviate_client import get_weaviate_client

client = get_weaviate_client()
client.collections.delete("JD_TEST")
client.collections.delete("CV")
client.close()
