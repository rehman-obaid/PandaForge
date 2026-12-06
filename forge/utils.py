import os
from pathlib import PureWindowsPath


def to_unix_path(*args):
    path = os.path.join(*args)
    
    if os.name != "nt":
        # Linux/Mac already are Unix-style, just ensure separators are forward slashes
        return path.replace("\\", "/")
    
    pw = PureWindowsPath(path)
    if len(pw.drive) == 2 and pw.drive[1] == ":":
        drive = pw.drive[0].lower()
        rest = pw.as_posix().split(":", 1)[1].lstrip("/")
        return f"/{drive}/{rest}"
    
    # Fallback for no drive letter (e.g., UNC path)
    return pw.as_posix()
