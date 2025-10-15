import os
import sys


def generate_tree(startpath, exclude_dirs=None):
    if exclude_dirs is None:
        exclude_dirs = ['.git', '__pycache__', 'migrations', 'venv', '.vscode', '.idea']

    for root, dirs, files in os.walk(startpath):
        # Исключаем ненужные папки
        dirs[:] = [d for d in dirs if d not in exclude_dirs]

        level = root.replace(startpath, '').count(os.sep)
        indent = '│   ' * level
        print(f"{indent}├── {os.path.basename(root)}/")

        subindent = '│   ' * (level + 1)
        for file in files:
            if not file.endswith('.pyc'):
                print(f"{subindent}├── {file}")


if __name__ == '__main__':
    generate_tree('.')