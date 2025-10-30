"""
PDF policy parser using pypdf to extract loan approval guidelines.
"""
from pypdf import PdfReader
from typing import Optional


class PolicyParser:
    """Parser for extracting loan policy text from PDF documents."""
    
    def __init__(self, pdf_path: str):
        """
        Initialize the policy parser.
        
        Args:
            pdf_path: Path to the loan policy PDF file
        """
        self.pdf_path = pdf_path
        self.policy_text = None
    
    def extract_text(self) -> str:
        """
        Extract text content from the PDF file.
        
        Returns:
            str: Extracted text from all pages
        """
        try:
            reader = PdfReader(self.pdf_path)
            pages = [page.extract_text() or "" for page in reader.pages]
            text = "\n".join(pages)
            # Normalize whitespace artifacts commonly seen in PDFs
            text = "\n".join(line.strip() for line in text.splitlines() if line.strip())
            self.policy_text = text
            return self.policy_text
                
        except FileNotFoundError:
            raise FileNotFoundError(f"PDF file not found: {self.pdf_path}")
        except Exception as e:
            raise Exception(f"Error reading PDF: {str(e)}")
    
    def get_policy_text(self) -> Optional[str]:
        """
        Get the extracted policy text.
        
        Returns:
            str: Policy text or None if not yet extracted
        """
        if self.policy_text is None:
            self.extract_text()
        return self.policy_text
