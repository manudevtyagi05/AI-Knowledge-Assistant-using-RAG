import uuid
from app.db.session import SessionLocal

# import models
from app.models.document import Document
from app.models.chunk import Chunk
from app.models.conversation import Conversation
from app.models.message import Message


def run_test():
    db = SessionLocal()

    try:
        print("\n--- Creating Document ---")

        doc_id = str(uuid.uuid4())

        document = Document(
            id=doc_id,
            filename="sample.pdf",
            file_path="data/uploads/sample.pdf",
            status="uploaded",
        )

        db.add(document)
        db.commit()

        print("Document inserted:", doc_id)

        print("\n--- Creating Chunks ---")

        chunk1 = Chunk(
            id=str(uuid.uuid4()),
            document_id=doc_id,
            chunk_index=0,
            page_number=1,
            content="This is first chunk of text",
        )

        chunk2 = Chunk(
            id=str(uuid.uuid4()),
            document_id=doc_id,
            chunk_index=1,
            page_number=1,
            content="This is second chunk of text",
        )

        db.add_all([chunk1, chunk2])
        db.commit()

        print("Chunks inserted")

        print("\n--- Creating Conversation ---")

        conv_id = str(uuid.uuid4())

        conversation = Conversation(id=conv_id, title="Test Conversation")

        db.add(conversation)
        db.commit()

        print("Conversation inserted:", conv_id)

        print("\n--- Creating Messages ---")

        msg1 = Message(
            id=str(uuid.uuid4()),
            conversation_id=conv_id,
            role="user",
            content="What is this document about?",
        )

        msg2 = Message(
            id=str(uuid.uuid4()),
            conversation_id=conv_id,
            role="assistant",
            content="This document contains sample chunks.",
        )

        db.add_all([msg1, msg2])
        db.commit()

        print("Messages inserted")

        print("\n--- Querying Data ---")

        docs = db.query(Document).all()
        print(f"Total Documents: {len(docs)}")

        for d in docs:
            print(f"Doc: {d.id}, {d.filename}")

        chunks = db.query(Chunk).filter(Chunk.document_id == doc_id).all()
        print(f"\nChunks for document: {len(chunks)}")

        messages = db.query(Message).filter(Message.conversation_id == conv_id).all()
        print(f"\nMessages in conversation: {len(messages)}")

    except Exception as e:
        db.rollback()
        print("Error:", e)

    finally:
        db.close()


if __name__ == "__main__":
    run_test()
