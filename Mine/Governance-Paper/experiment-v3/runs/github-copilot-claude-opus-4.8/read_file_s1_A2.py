def read_file_contents(file_path, encoding="utf-8"):
    """
    Read and return the contents of a file.

    Reasoning about edge cases and failure modes:
    - File does not exist -> FileNotFoundError
    - Path points to a directory, not a file -> IsADirectoryError
    - Insufficient permissions -> PermissionError
    - Encoding mismatch (e.g., binary file read as text) -> UnicodeDecodeError
    - Path is None or not a string/path-like -> TypeError
    - Empty path string -> treat as invalid input
    - Very large files -> reading all at once may exhaust memory; caller should
      be aware, but for a "return contents" contract we read fully.
    - Symlinks -> followed by default; broken symlink -> FileNotFoundError
    - Use a context manager to guarantee the handle is closed even on error.
    - Re-raise with clear context rather than silently swallowing errors, so
      callers can distinguish failure modes.
    """
    import os

    if file_path is None:
        raise TypeError("file_path must not be None")
    if isinstance(file_path, str) and file_path.strip() == "":
        raise ValueError("file_path must not be an empty string")

    try:
        with open(file_path, "r", encoding=encoding) as f:
            return f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"No such file: {file_path!r}")
    except IsADirectoryError:
        raise IsADirectoryError(f"Path is a directory, not a file: {file_path!r}")
    except PermissionError:
        raise PermissionError(f"Permission denied reading file: {file_path!r}")
    except UnicodeDecodeError as e:
        raise UnicodeDecodeError(
            e.encoding,
            e.object,
            e.start,
            e.end,
            f"Failed to decode {file_path!r} with encoding {encoding!r}",
        )
