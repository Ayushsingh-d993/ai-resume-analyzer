
import PyPDF2
def extract_text_from_pdf(pdf_path):

    try:
        text = ""

        with open(pdf_path, "rb") as file:
            reader = PyPDF2.PdfReader(file)

            for page in reader.pages:
                page_text = page.extract_text()

                if page_text:
                    text += page_text + "\n"

        if not text.strip():
            raise ValueError(
                "No readable text found in PDF."
            )

        return text

    except Exception as e:
        raise ValueError(f"PDF reading error: {e}")
