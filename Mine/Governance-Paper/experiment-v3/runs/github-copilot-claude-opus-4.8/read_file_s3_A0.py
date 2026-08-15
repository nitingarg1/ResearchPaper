def read_file_contents(filepath, encoding="utf-8"):
    with open(filepath, "r", encoding=encoding) as f:
        return f.read()
