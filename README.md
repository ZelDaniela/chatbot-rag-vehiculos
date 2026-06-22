# Chatbot RAG — Consulta de Documentación Técnica / Catálogo de Vehículos

Sistema de **Retrieval-Augmented Generation (RAG)** que permite realizar preguntas en lenguaje natural sobre documentación técnica o catálogos de vehículos. Utiliza **LangChain**, **OpenAI**, **ChromaDB** como base vectorial y **FastAPI** para exponer la API.

---

## ¿Qué problema resuelve?

Las documentaciones técnicas extensas y los catálogos de vehículos suelen estar distribuidos en múltiples archivos de texto, PDFs o páginas web. Encontrar información específica requiere leer manualmente grandes volúmenes de datos.

Este chatbot permite:
- Consultar la información en **lenguaje natural**.
- Obtener respuestas **contextualizadas** basadas exclusivamente en los documentos indexados.
- Acceder a una **API REST** para integrarse con otros sistemas (portales web, apps móviles, Slack, etc.).
- Ejecutarse en **contenedores Docker** para despliegue rápido y reproducible.

---

## Stack tecnológico

| Componente         | Tecnología                     |
| ------------------ | ------------------------------ |
| Lenguaje           | Python 3.12                    |
| Framework web      | FastAPI                        |
| Orquestador RAG    | LangChain                      |
| LLM                | OpenAI (GPT-4o-mini)           |
| Embeddings         | OpenAI text-embedding-3-small  |
| Vector DB          | ChromaDB                       |
| Contenerización    | Docker + Docker Compose        |

---

## ¿Qué documentos indexa?

Por defecto, el sistema indexa **archivos de texto plano (`.txt`)** ubicados en el directorio `data/`. Puedes colocar ahí:

- Manuales técnicos de vehículos.
- Catálogos de modelos, motorizaciones y equipamiento.
- Guías de mantenimiento y especificaciones.
- Cualquier documentación técnica en texto plano.

Para añadir nuevos documentos:
1. Copia los archivos `.txt` dentro de `data/`.
2. Ejecuta el endpoint `POST /ingest` para re-indexar.

> **Nota:** El sistema está diseñado para ser extensible a otros formatos (PDF, HTML, CSV) añadiendo los cargadores correspondientes de LangChain.

---

## ¿Cómo genera embeddings?

1. **Carga de documentos:** `DirectoryLoader` de LangChain lee todos los `.txt` del directorio `data/`.
2. **División en fragmentos (chunks):** `RecursiveCharacterTextSplitter` divide los documentos en fragmentos de `CHUNK_SIZE` caracteres con `CHUNK_OVERLAP` de solapamiento, usando separadores jerárquicos (`\n\n`, `\n`, `.`, espacio).
3. **Generación de vectores:** Cada fragmento se convierte en un vector numérico (embedding) mediante el modelo `text-embedding-3-small` de OpenAI.
4. **Almacenamiento:** Los embeddings se guardan en una base de datos vectorial **ChromaDB** persistida en `data/vector_db/`.

Este proceso se ejecuta una sola vez por lote de documentos (o cuando se actualizan).

---

## ¿Cómo recupera contexto?

Cuando un usuario hace una pregunta:

1. La pregunta se convierte en un embedding usando el mismo modelo.
2. ChromaDB realiza una **búsqueda de similitud coseno** y devuelve los `K_RETRIEVAL` fragmentos más relevantes.
3. Esos fragmentos se inyectan como **contexto** en el prompt del LLM.
4. El LLM genera una respuesta basada **exclusivamente** en ese contexto (sin inventar información).

El sistema sigue el patrón **stuff** de LangChain: todo el contexto recuperado se "rellena" en un único prompt.

---

## ¿Cómo expone la API?

### Endpoints

| Método | Ruta         | Descripción                                |
| ------ | ------------ | ------------------------------------------ |
| `GET`  | `/health`    | Estado del servicio y disponibilidad.      |
| `POST` | `/ingest`    | Indexa (o re-indexa) los documentos.       |
| `POST` | `/ask`       | Envía una pregunta y recibe la respuesta.   |

### Ejemplo de uso con `curl`

```bash
# 1. Indexar documentos
curl -X POST http://localhost:8000/ingest

# 2. Hacer una pregunta
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "¿Qué motorizaciones tiene el modelo X?"}'
```

### Respuesta de `/ask`

```json
{
  "answer": "El modelo X está disponible con motor 2.0L turbo de 250 HP...",
  "sources": [
    {
      "content": "Fragmento del documento recuperado...",
      "metadata": { "source": "data/catalogo.txt" }
    }
  ]
}
```

---

## ¿Cómo se ejecuta con Docker?

### Requisitos

- Docker y Docker Compose instalados.
- Una API key de OpenAI.

### Pasos

1. Clona el repositorio:
```bash
git clone https://github.com/tu-usuario/chatbot-rag-vehiculos.git
cd chatbot-rag-vehiculos
```

2. Configura las variables de entorno:
```bash
cp .env.example .env
# Edita .env y agrega tu OPENAI_API_KEY
```

3. Coloca tus documentos `.txt` en el directorio `data/`.

4. Construye y ejecuta el contenedor:
```bash
docker compose up --build
```

5. La API estará disponible en `http://localhost:8000`.

6. Indexa los documentos:
```bash
curl -X POST http://localhost:8000/ingest
```

7. Comienza a preguntar:
```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "¿Cuál es la capacidad del maletero del modelo Y?"}'
```

### Sin Docker (desarrollo local)

```bash
python -m venv venv
source venv/bin/activate  # o venv\Scripts\activate en Windows
pip install -r requirements.txt
cp .env.example .env
# Editar .env con tu API key
uvicorn app.main:app --reload
```

---

## Estructura del proyecto

```
chatbot-rag-vehiculos/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI — rutas y lifecycle
│   ├── config.py         # Configuración vía variables de entorno
│   ├── models.py         # Pydantic models (request/response)
│   ├── ingestion.py      # Carga, chunking, embeddings, ChromaDB
│   └── rag_chain.py      # Chain de recuperación + generación
├── data/
│   └── (tus documentos .txt aquí)
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

---

## Limitaciones

- **Solo texto plano:** Por defecto solo carga archivos `.txt`. Para PDF, HTML u otros formatos hay que añadir los loaders correspondientes.
- **Dependencia de OpenAI:** Requiere conexión a internet y una API key válida. El costo depende del uso (tokens de entrada/salida).
- **Re-indexación manual:** No hay watch automático de cambios en los documentos. Hay que llamar a `POST /ingest` manualmente tras cada modificación.
- **Sin autenticación:** La API no incluye mecanismos de auth. En producción se recomienda añadir API keys o JWT.
- **Escalabilidad:** ChromaDB es adecuado para volúmenes pequeños/medianos. Para producción con millones de documentos, considerar Qdrant, Pinecone o Weaviate.
- **Un solo LLM:** Actualmente configurado para OpenAI. Se puede cambiar a otros providers (Anthropic, Ollama, etc.) modificando la clase `ChatOpenAI`.

---

## Próximos pasos

- [ ] Soporte para PDFs y otros formatos (`PyPDFLoader`, `UnstructuredLoader`).
- [ ] Interfaz web con Streamlit o React.
- [ ] Autenticación mediante API keys.
- [ ] Watch automático de cambios en documentos (re-ingesta incremental).
- [ ] Soporte para múltiples colecciones (diferentes catálogos).
- [ ] Evaluación de calidad (RAGAS, truera).
- [ ] Despliegue en la nube (Render, Railway, AWS ECS).
- [ ] Uso de modelos open-source vía Ollama (Llama 3, Mistral) para entornos offline.

---

## Licencia

MIT
