# Document Support Assistant

## Demo video

https://github.com/user-attachments/assets/087f18a0-15f3-4517-8dc9-1f19d58688b4

The demo shows how a user asks a support question and gets an answer with a source citation.

A support Q&A demo built with React, Django REST Framework, and PostgreSQL
with pgvector. It combines keyword and semantic search to retrieve support
documents. When it finds enough evidence, it returns an answer with a source.

## Try the demo

Open the app and sign in with a local demo account.

| Question | Expected result |
| --- | --- |
| Regain access to my account | Explains how to request a password-reset link and cites **Reset your password**. |
| How do I cancel my subscription? | Shows “I couldn’t find an answer in the support documents.” |

Sign out and submit the first question again. The app asks you to sign in.

## Retrieval smoke test

On four sample queries and three seeded support documents, keyword search
ranked the expected document first for 3 of 4 queries. Hybrid search ranked
it first for all 4.


## Local setup

You’ll need Python 3 with `venv`, Docker, Node.js 22.13 or later in the 22.x
series, and an OpenAI API key for embeddings and generated answers.

### 1. Start PostgreSQL

From the repository root, run the following in the terminal you’ll use for
Django. Enter a password for the new local database when prompted.

```bash
export POSTGRES_DB=document_support
export POSTGRES_USER=postgres
export POSTGRES_HOST=127.0.0.1
export POSTGRES_PORT=5433
read -rsp 'Local PostgreSQL password: ' POSTGRES_PASSWORD
printf '\n'
export POSTGRES_PASSWORD

docker run -d --name document-support-db \
  -e POSTGRES_DB -e POSTGRES_USER -e POSTGRES_PASSWORD \
  -p 127.0.0.1:5433:5432 \
  pgvector/pgvector:pg17

docker exec document-support-db pg_isready -h 127.0.0.1 -U postgres -d document_support
```

If the readiness check reports that the server is starting, retry it until
it reports `accepting connections`.

### 2. Start Django

In the same terminal, install dependencies and load the sample documents.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_documents

read -rsp 'OpenAI API key: ' OPENAI_API_KEY
printf '\n'
export OPENAI_API_KEY
python manage.py embed_documents
```

Create a regular demo account, set its password, and start Django.

```bash
python manage.py shell -c 'from django.contrib.auth import get_user_model; get_user_model().objects.get_or_create(username="demo-customer")'
python manage.py changepassword demo-customer
python manage.py runserver 127.0.0.1:8000
```

### 3. Start React

In a second terminal, open the repository root. If you installed Node with
`nvm`, load it and select Node 22 before running npm.

```bash
source "${NVM_DIR:-$HOME/.nvm}/nvm.sh"
nvm use 22
node --version
```

Then install the frontend dependencies and start Vite.

```bash
cd frontend
npm ci && npm run dev
```

Open [http://127.0.0.1:5173](http://127.0.0.1:5173), sign in as
`demo-customer`, and try the questions below.
