
import pdfplumber
import sys

def debug_pdf_text(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            print(f"--- PAGE {i+1} ---")
            text = page.extract_text()
            if text:
                print(text)
            else:
                print("No text found on this page.")
            print("--- END PAGE ---")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        debug_pdf_text(sys.argv[1])
    else:
        print("Please provide a PDF file path.")
