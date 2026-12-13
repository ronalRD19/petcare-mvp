"""Arranca PetCare: python app.py y abre http://localhost:5000."""
import os

from petcare.api import create_app

app = create_app(
    os.environ.get("PETCARE_DB", "petcare.db"),
    secret_key=os.environ.get("SECRET_KEY", "cambiar-en-produccion"),
)

if __name__ == "__main__":
    app.run(port=int(os.environ.get("PORT", "5000")))
