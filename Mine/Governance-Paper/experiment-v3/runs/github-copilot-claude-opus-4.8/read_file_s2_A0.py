def read_file_contents(file_path, encoding="utf-8"):
    """Read and return the contents of a file.

    Args:
        file_path: Path to the file to read.
        encoding: Text encoding to use (default: "utf-8").

    Returns:
        The file contents as a string.

    Raises:
        FileNotFoundError: If the file does not exist.
        IOError: If the file cannot be read.
    """
    with open(file_path, "r", encoding=encoding) as f:
        return f.read()
