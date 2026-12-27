import json
import os
from pathlib import Path

import psycopg


def import_document(path: Path, email: str) -> int:
    data = json.loads(path.read_text(encoding="utf-8"))

    with psycopg.connect(
        host="localhost",
        port=5432,
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    ) as conn:
        print("Connected successfully")

        with conn.cursor() as cur:
            filename = data["filename"]

            cur.execute(
                """
                INSERT INTO documents (filename, user_id)
                VALUES (
                    %s,
                    (SELECT id FROM users WHERE email = %s)
                )
                RETURNING id;
                """,
                (filename, email),
            )

            doc_result = cur.fetchone()

            if doc_result is None:
                raise RuntimeError("Document was not inserted")

            document_id = doc_result[0]

            for page in data["pages"]:
                page_number = page["number"]
                page_text = page["text"]

                cur.execute(
                    """
                    INSERT INTO pages (page_number, text, document_id)
                    VALUES (%s, %s, %s)
                    """,
                    (page_number, page_text, document_id),
                )

    return document_id


def import_directory(directory: Path, email: str):
    for file_path in sorted(directory.glob("*.json")):
        try:
            document_id = import_document(file_path, email)
        except (OSError, json.JSONDecodeError, psycopg.Error, RuntimeError) as error:
            print(f"{file_path.name}: {error}")
        else:
            print(f"{file_path.name}: imported, id={document_id}")


# import_directory(Path("output"), "alex@example.com")
import_directory(Path("import_test"), "alex@example.com")
