def read_file(file_path, encoding="utf-8"):
    with open(file_path, "r", encoding=encoding) as f:
        return f.read()
