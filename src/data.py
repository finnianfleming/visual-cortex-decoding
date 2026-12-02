"""Read the single verified Figshare recording, in its original presentation order."""
import argparse
import hashlib
from pathlib import Path
from tempfile import NamedTemporaryFile
from shutil import copyfileobj
from urllib.request import urlopen

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "data/gratings_drifting_GT3_2019_04_05_1.npy"
URL = "https://ndownloader.figshare.com/files/15479240"
SHA256 = "03f750c426a6b5be8c90d41863d4e9a90e4afcc0df6fae370204c97d490860c8"
BINS_FILE = ROOT / "data/W3D4_stringer_oribinned1.npz"
BINS_URL = "https://osf.io/683xc/download"
BINS_SHA256 = "62ea7fd7964d596d098bd66eb5d005db75099bdd5837787bddaa9242923ad320"


def verify(path, expected=SHA256):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Recording checksum mismatch at {path}")


def download(path=FILE, url=URL, expected=SHA256):
    if path.exists():
        verify(path, expected)
        return
    path.parent.mkdir(exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, suffix=".part", delete=False) as f:
        temp = Path(f.name)
    try:
        with urlopen(url, timeout=180) as response, temp.open("wb") as out:
            copyfileobj(response, out)
        verify(temp, expected)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def load():
    verify(FILE)  # The source is a pickled dictionary. Verify before deserialising.
    recording = np.load(FILE, allow_pickle=True, encoding="latin1").item()
    x = recording["sresp"].T
    rotation = recording["istim"]
    if x.shape != (4442, 11311) or rotation.shape != (len(x),):
        raise ValueError("Unexpected response matrix or trial labels")
    if not np.isfinite(x).all() or not np.all((rotation >= 0) & (rotation < 2*np.pi)):
        raise ValueError("Invalid responses or source rotations")
    if not np.all(np.diff(recording["stimtimes"]) > 0):
        raise ValueError("Expected time-ordered trials")
    return x.astype(np.float32), np.rad2deg(rotation) % 180


def load_bins():
    verify(BINS_FILE, BINS_SHA256)
    with np.load(BINS_FILE, allow_pickle=False) as archive:
        x, y = archive["resp"], archive["stimuli"]
    if x.shape != (360, 23589) or not np.array_equal(y, np.arange(360)):
        raise ValueError("Unexpected Neuromatch matrix shape or rotation-bin labels")
    if not np.isfinite(x).all():
        raise ValueError("Nonfinite Neuromatch responses")
    return x.astype(np.float32), y.astype(np.float64)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["inspect", "download"])
    parser.add_argument("--bins", action="store_true", help="Use the averaged Neuromatch archive")
    args = parser.parse_args()
    path, url, digest = (BINS_FILE, BINS_URL, BINS_SHA256) if args.bins else (FILE, URL, SHA256)
    if args.action == "download":
        download(path, url, digest)
    x, angle = load_bins() if args.bins else load()
    unit = "angle bins" if args.bins else "trials"
    print(f"{path.name}: {x.shape[0]} {unit} x {x.shape[1]} neurons")
    print(f"Label range: {angle.min():.4f} to {angle.max():.4f} degrees")
