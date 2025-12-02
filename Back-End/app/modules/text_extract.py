

import pdfplumber
from PIL import Image
import pytesseract
from pdf2image import convert_from_bytes
from docx import Document
import io
import pandas as pd

class TextExtractor:
    allowed_formats = ["pdf", "docx", "txt", "csv", "xlsx", "xls"]
    text_type = None

    def __init__(self, file_stream: io.BytesIO, file_type="pdf", language="eng"):
        """
        Initialize the TextExtractor with a file and language.

        Args:
            file_stream (io.BytesIO): The file in binary format.
            file_type (str): The type of the file (default: "pdf").
            language (str): OCR language code (default: 'eng').
        """
        self.file_stream = file_stream
        self.file_type = file_type
        self.language = language
        pytesseract.pytesseract.tesseract_cmd = r"/usr/bin/tesseract"  # Adjust for your OS

    def extract_text(self):
        """
        Extract text from different file types.

        Returns:
            str: The extracted text.
        """
        if self.file_type not in self.allowed_formats:
            raise ValueError(f"Unsupported file format: {self.file_type}. Supported formats: {', '.join(self.allowed_formats)}")

        if self.file_type == "pdf":
            return self._extract_text_from_pdf()
        elif self.file_type == "docx":
            return self._extract_text_from_doc()
        elif self.file_type == "txt":
            return self._extract_text_from_txt()
        elif self.file_type in ["csv", "xlsx", "xls"]:
            return self._extract_text_from_csv_or_excel()
        else:
            raise ValueError(f"Unsupported file format: {self.file_type}")

    def _extract_text_from_pdf(self):
        """
        Extract text from a PDF using pdfplumber.

        Returns:
            str: Extracted text.
        """
        text = ""
        try:
            with pdfplumber.open(self.file_stream) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"

            if not text.strip():
                print("No text found in PDF. Using OCR...")
                text = self._extract_text_with_ocr()
        except Exception as e:
            print(f"Error in PDF text extraction: {e}. Using OCR as fallback...")
            text = self._extract_text_with_ocr()

        self.text_type = "text"
        return text

    def _extract_text_with_ocr(self):
        """
        Extract text from a scanned PDF using OCR.

        Returns:
            str: Extracted text.
        """
        text = ""
        try:
            images = convert_from_bytes(self.file_stream.read())  # FIXED
            for image in images:
                text += pytesseract.image_to_string(image, lang=self.language) + "\n"
        except Exception as e:
            print(f"OCR Extraction Error: {e}")

        self.text_type = "text"
        return text

    def _extract_text_from_doc(self):
        """
        Extract text from a DOCX file.

        Returns:
            str: Extracted text.
        """
        try:
            doc = Document(io.BytesIO(self.file_stream.read()))  # FIXED
            text = "\n".join([para.text for para in doc.paragraphs])
        except Exception as e:
            print(f"Error in DOCX extraction: {e}")
            text = ""

        self.text_type = "text"
        return text

    def _extract_text_from_txt(self):
        """
        Extract text from a TXT file.

        Returns:
            str: Extracted text.
        """
        try:
            text = self.file_stream.read().decode("utf-8")  # FIXED
        except Exception as e:
            print(f"Error in TXT extraction: {e}")
            text = ""

        self.text_type = "text"
        return text

    def _extract_text_from_csv_or_excel(self):
        """
        Extract text from CSV or Excel files.

        Returns:
            str: Extracted text.
        """
        try:
            if self.file_type == "csv":
                df = pd.read_csv(io.BytesIO(self.file_stream.read()))  # FIXED
            else:
                df = pd.read_excel(io.BytesIO(self.file_stream.read()))  # FIXED
            
            text = df.to_csv(index=False)
        except Exception as e:
            print(f"Error in CSV/Excel extraction: {e}")
            text = ""

        self.text_type = "csv"
        return text



# Example usage
if __name__ == "__main__":
    # Example PDF file and language
    pdf_path = "sample-copies-of-books.pdf"  # Replace with your PDF file path
    language = "eng"          # Replace with desired OCR language code (e.g., 'eng', 'spa', 'fra')

    # Create an instance of the PDFTextExtractor
    extractor = TextExtractor(pdf_file=pdf_path, language=language)

    # Extract text from the PDF
    extracted_text = extractor._extract_text_with_ocr()

    # Print or save the extracted text
    print(extracted_text)
    with open("output.txt", "w", encoding="utf-8") as text_file:
        text_file.write(extracted_text)

