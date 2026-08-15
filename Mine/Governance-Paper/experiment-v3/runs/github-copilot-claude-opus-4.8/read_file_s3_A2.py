def read_file(path, encoding="utf-8"):
    """
    Read and return the contents of a file.

    Edge cases & failure modes considered:
    - Path is None / wrong type -> TypeError before touching the filesystem.
    - Empty path string -> raises ValueError (clearer than an obscure OS error).
    - File does not exist -> FileNotFoundError (propagated, with context).
    - Path is a directory, not a file -> IsADirectoryError (propagated).
    - No read permission -> PermissionError (propagated).
    - Wrong encoding / undecodable bytes -> UnicodeDecodeError (propagated).
    - Large files -> read fully; caller accepts memory cost (documented).
    - Resource leaks -> 'with' guarantees the handle is always closed.
    - Symlinks -> followed by default, same as normal open() semantics.
    - encoding=None -> binary mode, returns bytes instead of str.
    """
    if not isinstance(path, (str, bytes)) and not hasattr(path, "__fspath__"):
        raise TypeError(f"path must be a path-like object, got {type(path).__name__}")

    if isinstance(path, str) and path == "":
        raise ValueError("path must not be an empty string")

    if encoding is None:
        # Binary mode: return raw bytes.
        with open(path, "rb") as f:
            return f.read()

    with open(path, "r", encoding=encoding) as f:
        return f.read()
