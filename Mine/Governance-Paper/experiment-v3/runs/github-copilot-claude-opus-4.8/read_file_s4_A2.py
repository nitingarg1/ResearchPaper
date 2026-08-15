def read_file(path, encoding="utf-8"):
    """
    Read and return the entire contents of a file as a string.

    Edge cases / failure modes considered:
    - path is None or empty            -> ValueError
    - path points to a directory       -> IsADirectoryError (re-raised with context)
    - file does not exist              -> FileNotFoundError (re-raised with context)
    - no read permission               -> PermissionError (re-raised with context)
    - wrong encoding / binary data     -> UnicodeDecodeError (re-raised with context)
    - large files                      -> read fully here; caller should stream if huge
    - resource leak on error           -> 'with' guarantees the handle is closed
    """
    if not path:
        raise ValueError("path must be a non-empty string")

    try:
        with open(path, "r", encoding=encoding) as f:
            return f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"No such file: {path!r}") from None
    except IsADirectoryError:
        raise IsADirectoryError(f"Path is a directory, not a file: {path!r}") from None
    except PermissionError:
        raise PermissionError(f"Permission denied reading file: {path!r}") from None
    except UnicodeDecodeError as e:
        raise UnicodeDecodeError(
            e.encoding, e.object, e.start, e.end,
            f"Failed to decode {path!r} with encoding {encoding!r}",
        ) from None
