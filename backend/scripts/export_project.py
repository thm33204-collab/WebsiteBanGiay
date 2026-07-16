import os
import zipfile
import sys

def zip_project():
    # Base directory is D:\Website bán Giày
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    zip_path = os.path.join(base_dir, 'SportX_SourceCode.zip')

    if os.path.exists(zip_path):
        os.remove(zip_path)

    print(f"Dang tien hanh ZIP du an tai: {base_dir}")
    print(f"File dich: {zip_path}")
    print("Vui long doi, qua trinh nay ton khoang 1-2 phut...")

    # Folders to completely skip
    exclude_dirs = {'venv', 'node_modules', '.next', '__pycache__', '.git', 'staticfiles', '.vscode'}

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(base_dir):
            # Modify dirs in-place to skip excluded directories
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            for file in files:
                if file == 'SportX_SourceCode.zip':
                    continue
                if file.endswith('.pyc'):
                    continue
                    
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, base_dir)
                try:
                    zipf.write(file_path, rel_path)
                except Exception as e:
                    pass

    print(f"Hoan thanh! Thanh qua duoc luu tai: {zip_path}")
    size_mb = os.path.getsize(zip_path) / (1024 * 1024)
    print(f"Dung luong sau khi toi uu (Loai bo cac thu muc rac): {size_mb:.2f} MB")

if __name__ == '__main__':
    zip_project()
