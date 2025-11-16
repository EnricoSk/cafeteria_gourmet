import os
import pymysql
from dotenv import load_dotenv

# Carrega o arquivo .env
load_dotenv()

print("🔍 Testando conexão com o MySQL...")

try:
    connection = pymysql.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASS"),
        database=os.getenv("DB_NAME"),
        port=int(os.getenv("DB_PORT")),
    )

    print("✅ Conexão bem-sucedida ao MySQL!")
    connection.close()

except pymysql.MySQLError as e:
    print("❌ Erro ao conectar ao MySQL:")
    print(e)

except Exception as e:
    print("❌ Erro inesperado:")
    print(e)
