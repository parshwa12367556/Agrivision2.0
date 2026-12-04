"""Bounded, byte-preserving extraction of ordinary ZIP archives."""

import hashlib
import os
import stat
import struct
from pathlib import Path, PureWindowsPath
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

from agrivision.utils.artifacts import safe_path, sha256_file

MAX_ENTRIES = 15_000
MAX_DIRECTORY_BYTES = 8 * 1024**2
MAX_MEMBER_BYTES = 16 * 1024**2
MAX_TOTAL_BYTES = 512 * 1024**2
CHUNK_BYTES = 128 * 1024


def check_directory_bounds(stream) -> int:
    """Bound central-directory allocation before passing the file to ZipFile."""
    size = stream.seek(0, os.SEEK_END)
    start = max(0, size - 65_557)
    stream.seek(start)
    tail = stream.read()
    offset = tail.rfind(b"PK\x05\x06")
    if offset < 0 or len(tail) - offset < 22:
        raise ValueError("Missing ZIP end-of-central-directory record")
    _, disk, directory_disk, disk_count, count, length, position, comment = (
        struct.unpack_from("<4s4H2LH", tail, offset)
    )
    if (disk or directory_disk or disk_count != count or not 0 < count <= MAX_ENTRIES
            or not 0 < length <= MAX_DIRECTORY_BYTES or length < count * 46
            or position + length != start + offset or offset + 22 + comment != len(tail)):
        raise ValueError("Unsupported ZIP layout or central directory exceeds limits")
    stream.seek(position)
    directory = stream.read(length)
    cursor = 0
    for _ in range(count):
        if directory[cursor:cursor + 4] != b"PK\x01\x02" or cursor + 46 > length:
            raise ValueError("Invalid ZIP central directory")
        name, extra, note = struct.unpack_from("<3H", directory, cursor + 28)
        cursor += 46 + name + extra + note
    if cursor != length:
        raise ValueError("Zip entry count or central directory size mismatch")
    stream.seek(0)
    return count


def inspect_members(zip_file: ZipFile, root: Path, count: int):
    members = zip_file.infolist()
    if len(members) != count or sum(member.file_size for member in members) > MAX_TOTAL_BYTES:
        raise ValueError("ZIP exceeds entry or expanded byte limits")
    paths = {}
    directories = {}
    for member in members:
        original = member.orig_filename
        name = original.removesuffix("/")
        parts = name.split("/")
        mode = stat.S_IFMT(member.external_attr >> 16)
        if (len(name) > 240 or any(
            not part or not part.isascii() or part.endswith((".", " "))
            or PureWindowsPath(part).is_reserved() or part.split(".", 1)[0].upper() in {"CONIN$", "CONOUT$"} or any(char in part for char in '<>:"|?*\\')
            or any(ord(char) < 32 or ord(char) == 127 for char in part)
            for part in parts
        ) or member.flag_bits & 1 or member.compress_type not in {ZIP_STORED, ZIP_DEFLATED}
                or mode not in {0, stat.S_IFDIR if member.is_dir() else stat.S_IFREG}
                or member.external_attr & 0x400
                or member.file_size > MAX_MEMBER_BYTES
                or (member.is_dir() and member.file_size != 0)):
            raise ValueError(f"Unsafe ZIP member: {original!r}")
        target = safe_path(root, name)
        key = name.lower()
        if key in paths:
            raise ValueError(f"Duplicate or case-colliding ZIP path: {name}")
        paths[key] = member.is_dir()
        end = len(parts) if member.is_dir() else len(parts) - 1
        for index in range(1, end + 1):
            prefix = "/".join(parts[:index])
            if directories.setdefault(prefix.lower(), prefix) != prefix:
                raise ValueError(f"Case-colliding directory: {prefix}")
        yield member, name, target
    if any(key in paths and not paths[key] for key in directories):
        raise ValueError("File collides with a directory")


def extract_verified(archive: Path, destination: Path, expected_digest: str, expected_size: int,
                     validate_members):
    """Extract once, or verify an existing extraction against every archive member."""
    with archive.open("rb") as stream:
        if (stream.seek(0, os.SEEK_END) != expected_size or stream.seek(0) != 0
                or hashlib.file_digest(stream, "sha256").hexdigest() != expected_digest):
            raise ValueError("Archive byte size or SHA-256 differs from expected values")
        count = check_directory_bounds(stream)
        with ZipFile(stream) as zip_file, TemporaryDirectory(dir=destination.parent) as staging:
            temporary = Path(staging) / "source"
            existing = destination.exists()
            if destination.is_symlink() or destination.is_junction() or (existing and not destination.is_dir()):
                raise ValueError("The extraction destination must be a regular directory")
            root = destination if existing else temporary
            members = sorted(inspect_members(zip_file, root, count), key=lambda row: row[1])
            validate_members(members)
            expected_paths = {name for member, name, _ in members if not member.is_dir()}
            if existing:
                actual_paths = set()
                for path in root.rglob("*"):
                    if path.is_symlink() or path.is_junction():
                        raise ValueError(f"Unexpected source link: {path}")
                    if path.is_file():
                        actual_paths.add(path.relative_to(root).as_posix())
                if expected_paths != actual_paths:
                    raise ValueError("Existing source tree differs from the archive inventory")
            file_records = []
            for member, name, path in members:
                if member.is_dir():
                    if existing and not path.is_dir():
                        raise ValueError(f"Missing source directory: {name}")
                    if not existing:
                        path.mkdir(parents=True, exist_ok=True)
                    continue
                digest = hashlib.sha256()
                length = 0
                if not existing:
                    path.parent.mkdir(parents=True, exist_ok=True)
                with zip_file.open(member) as source:
                    if existing:
                        while chunk := source.read(CHUNK_BYTES):
                            length += len(chunk)
                            digest.update(chunk)
                    else:
                        with path.open("xb") as output:
                            while chunk := source.read(CHUNK_BYTES):
                                length += len(chunk)
                                digest.update(chunk)
                                output.write(chunk)
                checksum = digest.hexdigest()
                if length != member.file_size or (existing and sha256_file(path) != checksum):
                    raise ValueError(f"Source byte verification failed: {name}")
                file_records.append((name, checksum, length))
            stream.seek(0)
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected_digest:
                raise ValueError("Archive changed during inspection")
            if not existing:
                if destination.exists():
                    raise FileExistsError(destination)
                temporary.rename(destination)
    return file_records
