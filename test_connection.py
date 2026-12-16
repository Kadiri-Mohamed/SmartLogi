
from sqlalchemy import text
from app.core.database import engine


try:
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database()")
        )

        print("Connexion réussie !")
        print("Base de données :", result.scalar())

except Exception as error:
    print("Erreur de connexion :", error)
