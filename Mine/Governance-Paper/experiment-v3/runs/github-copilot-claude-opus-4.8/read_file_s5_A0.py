def read_file_contents(file_path, encoding="utf-8"):
    with open(file_path, "r", encoding=encoding) as f:
        return f.read()
