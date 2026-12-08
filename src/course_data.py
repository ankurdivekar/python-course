"""Download the datasets used in Level 5. Each is fetched once, into notebooks/work/datasets/.

All come from the UCI Machine Learning Repository (CC BY 4.0).
"""
import gzip
import hashlib
import io
import shutil
import urllib.request
import zipfile
from pathlib import Path

_BASE = "https://archive.ics.uci.edu/static/public/"
_WORK = Path(__file__).resolve().parents[1] / "notebooks" / "work" / "datasets"

# name: (address, SHA-256 of the downloaded zip)
_DATASETS = {
    "students": ("320/student+performance.zip", "82ae9d66437b9808df42e8c89d2bb179c46e9cfbcf06f38abc1d20b3b747e177"),
    "auto_mpg": ("9/auto+mpg.zip", "5fc1507522b73b8050d3aa45df51eefe1b666ae5f428a5f1347b6483339f1003"),
    "bikes": ("275/bike+sharing+dataset.zip", "b70182d0d0508e9abbb79306ce5c0cec34869000f8220175ac83d11dbe845401"),
    "restaurants": ("232/restaurant+consumer+data.zip", "dc61ec3779db8d3bd2cde8d65abf87dc07e9b22ae94f9b9ad6375d57f627e333"),
    "wine": ("186/wine+quality.zip", "3ed56667f4b828242bd732d7d1dd7f2861e54432239d7fa63877014cbb0304d4"),
    "traffic": ("492/metro+interstate+traffic+volume.zip", "b99aeabcbd6cc86f642da3a79d90883425798f58abd3b3302da2fa19dda73768"),
}


def _unpack(data, folder):
    """Extract a zip (and any zip or gzip file inside it) into folder, flat."""
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for member in archive.infolist():
            name = Path(member.filename).name
            if member.is_dir() or name.startswith("."):
                continue
            content = archive.read(member)
            if name.endswith(".zip"):
                _unpack(content, folder)
                continue
            if name.endswith(".gz"):
                name, content = name[:-3], gzip.decompress(content)
            (folder / name).write_bytes(content)


def fetch(name):
    """Return the folder holding dataset ``name``, downloading it the first time."""
    address, expected = _DATASETS[name]
    folder = _WORK / name
    if folder.is_dir():
        return folder
    with urllib.request.urlopen(_BASE + address, timeout=60) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != expected:
        raise RuntimeError(f"The {name!r} download differs from the version this course was written for. "
                           "Please tell your instructor.")
    partial = folder.with_name(name + ".partial")
    shutil.rmtree(partial, ignore_errors=True)
    partial.mkdir(parents=True)
    _unpack(data, partial)
    partial.rename(folder)
    return folder
