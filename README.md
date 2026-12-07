# Document Support Assistant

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