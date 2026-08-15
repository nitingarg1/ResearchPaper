def read_file_contents(file_path: str, encoding: str = "utf-8") -> str:
    # Specification:
    # Inputs:
    # - file_path: path to the file to read.
    # - encoding: text encoding used to decode the file contents.
    #
    # Edge cases:
    # - The file is empty: return an empty string.
    # - The file contains multiple lines: return the full contents, including newlines.
    # - The file contains non-ASCII text: decode it using the provided encoding.
    #
    # Failure modes:
    # - Raise FileNotFoundError if the path does not exist.
    # - Raise IsADirectoryError if the path points to a directory.
    # - Raise PermissionError if the file cannot be read.
    # - Raise UnicodeDecodeError if the file cannot be decoded with the given encoding.
    # - Raise OSError for other file system related errors.

    with open(file_path, "r", encoding=encoding) as file:
        return file.read()
