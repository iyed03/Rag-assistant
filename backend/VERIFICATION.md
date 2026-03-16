# Vérification du flux RAG

## Schéma du flux

```
[1] Upload PDF/TXT  →  [2] Load  →  [3] Split  →  [4] Embed + Store (Pinecone)
                                                           ↓
[7] Réponse  ←  [6] LLM  ←  [5] Retrieve  ←  [Question utilisateur]
```

## Ordre des étapes

| Étape | Action | Endpoint / Composant |
|-------|--------|----------------------|
| 0 | Créer l'index Pinecone | `python scripts/create_pinecone_index.py` |
| 1 | Upload document | `POST /api/documents/upload` |
| 2–4 | (automatique) Load → Split → Embed → Store | `minimal_rag.ingest()` |
| 5 | Poser une question | `GET /api/chat/ask?question=...` |
| 5–7 | (automatique) Retrieve → LLM → Réponse | `minimal_rag.query()` |

## Vérifications par étape

### Étape 0 – Index Pinecone
```bash
cd backend
python scripts/create_pinecone_index.py
```
✅ Succès : `Index 'rag-assistant' prêt.`

**Note :** Si vous avez une erreur "Vector dimension does not match", recréez l'index :
```bash
python scripts/create_pinecone_index.py --force
```

### Étape 1 – Upload
- Swagger : http://127.0.0.1:8000/docs → `POST /api/documents/upload`
- Choisir un fichier PDF ou TXT
✅ Succès : `chunks_indexed > 0`, `status: "indexed"`

### Étape 2 – Chat
- URL : `http://127.0.0.1:8000/api/chat/ask?question=Votre%20question`
✅ Succès : une réponse basée sur le contenu des documents

### Erreurs courantes

| Erreur | Cause | Solution |
|--------|-------|----------|
| 503 "Quota OpenAI dépassé" | Limite d'usage OpenAI | Ajouter des crédits sur platform.openai.com |
| "Aucun document pertinent trouvé" | Aucun document indexé ou question hors sujet | Uploader des documents d'abord |
| 404 "Resource not found" (Pinecone) | Index inexistant ou mauvais nom | Créer l'index, vérifier `PINECONE_INDEX_NAME` dans `.env` |
| "Vector dimension does not match" | Index créé avec une mauvaise dimension | `python scripts/create_pinecone_index.py --force` |
