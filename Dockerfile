# Image Python légère servant de base à l'application.
FROM python:3.11-slim

# Évite les fichiers .pyc et rend les journaux visibles immédiatement.
# Définit aussi la version affichée par l'API.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_VERSION=1.0.0

# Définit le dossier de travail dans l'image.
WORKDIR /app

# Installe les dépendances séparément pour pouvoir réutiliser cette couche en cache.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie le code du projet dans l'image.
COPY . .
# Crée un utilisateur sans privilèges et lui donne accès aux fichiers de l'application.
RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

# Documente le port utilisé par l'API.
EXPOSE 8000

# Démarre le serveur Uvicorn sur toutes les interfaces du conteneur.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
