import pypdf
import pandas as pd
import io

def load_document(filename, file_bytes):
    if filename.endswith('.pdf'):
        pdf = pypdf.PdfReader(io.BytesIO(file_bytes))
        return " ".join([page.extract_text() for page in pdf.pages])
    elif filename.endswith('.csv'):
        df = pd.read_csv(io.BytesIO(file_bytes))
        return df.to_string()
    return ""

def chunk_text(text, size=1000):
    return [text[i:i+size] for i in range(0, len(text), size)]
