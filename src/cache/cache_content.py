import os
import dotenv
from google import genai
from google.genai import types

dotenv.load_dotenv()


class CacheContent:
    def __init__(self, provider: str):
        self.provider = provider
        self.client = genai.Client()
        self.model = os.getenv("MODEL_BASE")

        self.start()

    def start(self):
        self.cache = self.client.caches.create(
            model=self.model,
            config=types.CreateCachedContentConfig(
                display_name="Cached Content",
                system_instruction=(
                    """
                    Você é um assitente pessoal, e sua função é auxiliar em qualquer dúvida que lhe for direcionada.
                    Utilize as ferramentas disponíveis para auxiliar a responder ao usuário.
                    """
                ),
                ttl="300s",
            ),
        )

    def get_cache(self):
        return self.cache.name
