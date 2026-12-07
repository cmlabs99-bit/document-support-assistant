from openai import OpenAI


def embed_texts(texts):
    client = OpenAI(timeout=15.0, max_retries=0)
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=texts,
    )
    return [item.embedding for item in sorted(response.data, key=lambda item: item.index)]