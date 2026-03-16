# RAG Assistant - Frontend

Interface Angular pour le RAG Assistant.

## Lancer l'application

1. **Démarrer le backend** (dans un terminal) :
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

2. **Démarrer le frontend** :
   ```bash
   cd frontend
   npm start
   ```

3. Ouvrir http://localhost:4200

## Fonctionnalités

- **Import de documents** : glisser-déposer ou clic pour uploader des PDF ou TXT
- **Chat** : poser des questions sur le contenu des documents indexés
