"""Conexão com o Supabase (banco remoto da equipe). Criada só quando usada,
assim o site não cai se o .env estiver faltando."""
import os
from dotenv import load_dotenv

load_dotenv()
_client = None


def get_supabase():
    global _client
    if _client is None:
        from supabase import create_client
        url, key = os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY")
        if not url or not key:
            raise RuntimeError("Configure SUPABASE_URL e SUPABASE_KEY no arquivo .env")
        _client = create_client(url, key)
    return _client
