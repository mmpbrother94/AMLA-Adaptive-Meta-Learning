from pathlib import Path
import docx

p = Path('AMLA_IEEE_Research_Paper_MultiModal.docx')
print('exists', p.exists())
print('size', p.stat().st_size if p.exists() else None)
doc = docx.Document(p)
texts = [para.text for para in doc.paragraphs if para.text.strip()]
print('paragraphs', len(texts))
for i, t in enumerate(texts[:120], 1):
    print(f'{i}: {t}')
