from app.utils.pdf_loader import load_pdf_pages
from app.utils.helpers import clean_text


def test_pdf():
    file_path = "data/uploads/sample.pdf"

    pages = load_pdf_pages(file_path)

    print(f"Total pages loaded: {len(pages)}")

    for i, doc in enumerate(pages, start=1):
        page_number = doc.metadata.get("page")
        source = doc.metadata.get("source")

        print(f"\nPage {i}")
        print(f"Source: {source}")
        print(f"Metadata page index: {page_number}")
        print(clean_text(doc.page_content)[:500])


if __name__ == "__main__":
    test_pdf()
