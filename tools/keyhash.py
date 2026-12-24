"""Hash the exact bytes that will be revealed."""
import hashlib
import sys
from pathlib import Path


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


if __name__ == "__main__":
    print(digest(sys.argv[1]))
