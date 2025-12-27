import os

# Pega as variáveis de ambiente
TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = os.getenv("GUILD_ID")
CATEGORY_ID = os.getenv("CATEGORY_ID")
STAFF_ROLE_ID = os.getenv("STAFF_ROLE_ID")

# Converte para inteiro
try:
    GUILD_ID = int(GUILD_ID)
    CATEGORY_ID = int(CATEGORY_ID)
    STAFF_ROLE_ID = int(STAFF_ROLE_ID)
except (TypeError, ValueError):
    raise ValueError("Alguma variável de ambiente não foi definida ou não é um número válido!")

# Checagem de token
if not TOKEN:
    raise ValueError("O token do bot não está definido!")
