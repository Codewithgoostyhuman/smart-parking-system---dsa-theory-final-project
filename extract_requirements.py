
import os
import sys
import re

def extract_text_from_pdf(pdf_path):
    print(f"Attempting to read: {pdf_path}")
    
    # Method 1: Try pypdf
    try:
        import pypdf
        print("Using pypdf...")
        reader = pypdf.PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except ImportError:
        print("pypdf not found.")
    except Exception as e:
        print(f"pypdf error: {e}")

    # Method 2: Try PyPDF2
    try:
        import PyPDF2
        print("Using PyPDF2...")
        reader = PyPDF2.PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except ImportError:
        print("PyPDF2 not found.")
    except Exception as e:
        print(f"PyPDF2 error: {e}")
        
    # Method 3: Naive string extraction (fallback)
    print("Falling back to raw string extraction...")
    text = ""
    try:
        with open(pdf_path, 'rb') as f:
            content = f.read()
            # Find sequence of printable characters
            # This is very rough but might get us the headers/bullet points
            import string
            printable = set(bytes(string.printable, 'ascii'))
            
            current_string = []
            for byte in content:
                if byte in printable:
                    current_string.append(chr(byte))
                else:
                    if len(current_string) > 4:
                        text += "".join(current_string) + "\n"
                    current_string = []
    except Exception as e:
        print(f"Raw extraction error: {e}")
        
    return text

if __name__ == "__main__":
    pdf_path = r"c:\Users\lenovo\Desktop\dsa project final\Smart Parking Allocation & Zone Management System.pdf"
    if not os.path.exists(pdf_path):
        print("File not found!")
        sys.exit(1)
        
    content = extract_text_from_pdf(pdf_path)
    print("\n" + "="*50)
    print("EXTRACTED CONTENT:")
    print("="*50)
    print(content)
