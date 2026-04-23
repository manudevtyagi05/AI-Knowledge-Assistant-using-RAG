from app.db.session import SessionLocal
from app.services.ingestion_service import IngestionService


def test_ingestion():
    db = SessionLocal()

    try:
        service = IngestionService(db)

        result = service.ingest_pdf(
            filename="sample.pdf",
            file_path="data/uploads/sample.pdf",
        )

        print("\nIngestion Result:")
        print(result)

    finally:
        db.close()


if __name__ == "__main__":
    test_ingestion()
