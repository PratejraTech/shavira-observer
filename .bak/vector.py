from typing import List
import weaviate


client = weaviate.Client("http://localhost:8080")

schema = {
    "classes": [
        {
            "class": "Document",
            "description": "A text document for retrieval or RAG",
            "vectorizer": "text2vec-openai",
            "properties": [
                {"name": "title", "dataType": ["text"]},
                {"name": "content", "dataType": ["text"]},
                {"name": "category", "dataType": ["text"]},
                {"name": "timestamp", "dataType": ["date"]},
            ]
        }
    ]
}

client.schema.delete_all()       # optional: reset schema
client.schema.create(schema)
import schema


from tqdm import tqdm

with client.batch(
    batch_size=50
) as batch:
    for i, row in tqdm(df.iterrows(), total=len(df)):
        data_obj = {
            "title": row["title"],
            "content": row["content"],
            "category": row.get("category", "general"),
        }

        batch.add_data_object(
            data_obj,
            class_name="Document"
        )

