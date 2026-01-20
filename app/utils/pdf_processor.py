from pypdf import PdfReader
import os

class PDFProcessor:
    
    @staticmethod
    def extract_text(file_path: str) -> str:
        try:
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            raise Exception(f"Failed to extract text from PDF: {str(e)}")
    
    @staticmethod
    def validate_pdf(file_path: str) -> bool:
        try:
            reader = PdfReader(file_path)
            return len(reader.pages) > 0
        except:
            return False