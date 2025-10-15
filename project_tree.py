import os


def show_project_tree():
    """Показывает только важные файлы проекта"""

    # Папки и файлы которые нужно игнорировать
    EXCLUDE_DIRS = {
        '__pycache__', '.git', 'venv', '.vscode', '.idea',
        'node_modules', 'migrations', 'staticfiles', 'media'
    }

    EXCLUDE_FILES = {
        '.pyc', '.pyo', '.pyd', '.db', '.sqlite3',
        '.log', '.tmp', '.cache', '.DS_Store'
    }

    # Важные файлы которые всегда показывать
    IMPORTANT_FILES = {
        '__init__.py', 'settings.py', 'urls.py', 'views.py',
        'models.py', 'forms.py', 'admin.py', 'apps.py',
        'manage.py', 'requirements.txt'
    }

    def should_include(file_path, is_dir=False):
        if is_dir:
            return os.path.basename(file_path) not in EXCLUDE_DIRS
        else:
            filename = os.path.basename(file_path)
            # Всегда показываем важные файлы
            if filename in IMPORTANT_FILES:
                return True
            # Игнорируем файлы с исключаемыми расширениями
            return not any(filename.endswith(ext) for ext in EXCLUDE_FILES)

    def print_tree(start_path, prefix="", is_last=True):
        if not os.path.exists(start_path):
            return

        # Получаем элементы и сортируем (папки сначала)
        try:
            items = sorted(os.listdir(start_path))
        except PermissionError:
            return

        # Разделяем папки и файлы
        dirs = [item for item in items
                if os.path.isdir(os.path.join(start_path, item)) and
                should_include(os.path.join(start_path, item), True)]

        files = [item for item in items
                 if os.path.isfile(os.path.join(start_path, item)) and
                 should_include(os.path.join(start_path, item), False)]

        # Сортируем папки и файлы
        dirs.sort()
        files.sort()

        all_items = dirs + files
        total_items = len(all_items)

        for i, item in enumerate(all_items):
            item_path = os.path.join(start_path, item)
            is_directory = os.path.isdir(item_path)
            is_last_item = (i == total_items - 1)

            # Определяем символы для отрисовки
            connector = "└── " if is_last_item else "├── "

            print(f"{prefix}{connector}{item}{'/' if is_directory else ''}")

            if is_directory:
                extension = "    " if is_last_item else "│   "
                print_tree(item_path, prefix + extension, is_last_item)

    print("🌳 СТРУКТУРА ПРОЕКТА MMORPG_BOARD:")
    print(".")
    print_tree(".")


if __name__ == "__main__":
    show_project_tree()