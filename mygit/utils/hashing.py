import hashlib


def hash_bytes(data: bytes) -> str:
    """Return the SHA-1 hash of the given bytes."""
    return hashlib.sha1(data).hexdigest()