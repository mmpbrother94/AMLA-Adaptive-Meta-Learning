from pathlib import Path
import os
import zipfile

root = Path(__file__).resolve().parent
zip_path = root / 'FinalYr_project.zip'
exclude_dirs = {'.git', '.venv', '.venv-1', '__pycache__', '.pytest_cache'}

with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = Path(dirpath).relative_to(root)
        if any(part in exclude_dirs for part in rel_dir.parts):
            continue
        for filename in filenames:
            if filename.endswith('.pyc') or filename == zip_path.name:
                continue
            file_path = Path(dirpath) / filename
            rel_path = file_path.relative_to(root)
            zf.write(file_path, rel_path)

print(f'Created zip archive: {zip_path}')
