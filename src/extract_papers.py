
from pathlib import Path
import fitz  # PyMuPDF


PROJECT_ROOT = Path(__file__).resolve().parent.parent
PAPERS_DIR = PROJECT_ROOT / "papers"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "extracted"

PAIRS = ["pair1", "pair2", "pair3"]
PAPER_FILES = ["Paper_A.pdf", "Paper_B.pdf"]


def extract_pdf_text(pdf_path: Path) -> str:
    """Extract text from every page of a PDF."""
    document = fitz.open(pdf_path)

    pages = []

    for page_number, page in enumerate(document, start=1):
        page_text = page.get_text("text").strip()

        if page_text:
            pages.append(
                f"\n--- Page {page_number} ---\n{page_text}"
            )

    document.close()
    return "\n".join(pages)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    successful = 0

    for pair in PAIRS:
        pair_output_dir = OUTPUT_DIR / pair
        pair_output_dir.mkdir(parents=True, exist_ok=True)

        for paper_file in PAPER_FILES:
            pdf_path = PAPERS_DIR / pair / paper_file

            if not pdf_path.exists():
                print(f"[ERROR] PDF not found: {pdf_path}")
                continue

            print(f"Extracting: {pair}/{paper_file}")

            try:
                extracted_text = extract_pdf_text(pdf_path)

                if len(extracted_text.strip()) < 500:
                    print(
                        f"[WARNING] Very little text extracted "
                        f"from {pdf_path.name}. Check whether it is scanned."
                    )
                    continue

                output_name = pdf_path.stem + ".txt"
                output_path = pair_output_dir / output_name

                output_path.write_text(
                    extracted_text,
                    encoding="utf-8"
                )

                print(
                    f"[SUCCESS] Saved {output_path.relative_to(PROJECT_ROOT)} "
                    f"({len(extracted_text)} characters)"
                )

                successful += 1

            except Exception as error:
                print(f"[ERROR] Could not process {pdf_path}: {error}")

    print(f"\nExtraction completed: {successful}/6 PDFs processed.")

    if successful != 6:
        print("Please resolve the missing or failed PDFs before continuing.")


if __name__ == "__main__":
    main()
