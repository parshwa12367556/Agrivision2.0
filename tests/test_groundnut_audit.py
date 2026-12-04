from zipfile import ZipFile, ZipInfo

import pytest
from PIL import Image

from agrivision.datasets.archives import extract_verified
from agrivision.datasets.groundnut_audit import read_image, write_duplicates
from agrivision.datasets.quality import SourceImage
from agrivision.utils.artifacts import sha256_file


def extract(archive, destination):
    return extract_verified(
        archive, destination, sha256_file(archive), archive.stat().st_size, lambda members: None
    )


def test_extract_preserves_bytes_and_verifies_existing_source(tmp_path):
    archive = tmp_path / "source.zip"
    destination = tmp_path / "raw"
    with ZipFile(archive, "w") as output:
        output.writestr("publisher/train/label/a.jpg", b"fixture")
    first = extract(archive, destination)
    assert extract(archive, destination) == first
    source_file = destination / first[0][0]
    assert source_file.read_bytes() == b"fixture"
    source_file.write_bytes(b"altered")
    with pytest.raises(ValueError, match="byte verification"):
        extract(archive, destination)


@pytest.mark.parametrize("member", ["../escape", "root/CON.jpg", "root/a.jpg:stream",
                                    "root/.. /escape", "C:/root/image.jpg"])
def test_rejects_unsafe_zip_paths(tmp_path, member):
    archive = tmp_path / "source.zip"
    destination = tmp_path / "raw"
    with ZipFile(archive, "w") as output:
        output.writestr(member, b"fixture")
    with pytest.raises(ValueError):
        extract(archive, destination)
    assert not destination.exists()


def test_rejects_case_collision_and_links(tmp_path):
    for names in (("Root/A.jpg", "root/b.jpg"), ("root/link.jpg",)):
        archive = tmp_path / "source.zip"
        with ZipFile(archive, "w") as output:
            for name in names:
                member = ZipInfo(name)
                member.create_system = 3
                if "link" in name:
                    member.external_attr = 0o120777 << 16
                output.writestr(member, b"fixture")
        with pytest.raises(ValueError):
            extract(archive, tmp_path / "raw")


def test_decode_and_deterministic_candidate_reports(tmp_path):
    image_path = tmp_path / "synthetic.png"
    Image.new("RGB", (32, 16), "green").save(image_path)
    assert read_image(image_path) == (32, 16, "PNG", "0000000000000000")

    def row(name, label, split, digest, dhash):
        return SourceImage(name, label, split, digest, 1, 32, 16, "PNG", dhash, None)

    rows = [row("a", "one", "train", "a", "0000000000000000"),
            row("b", "two", "test", "a", "0000000000000000"),
            row("c", "one", "train", "b", "0000000000000001")]
    exact, near = write_duplicates(tmp_path, rows)
    assert exact == {"groups": 1, "affected_images": 2, "excess_copies": 1,
                     "cross_label": 1, "cross_split": 1}
    assert near == {"pairs": 1, "cross_label": 1, "cross_split": 1}
    assert (tmp_path / "near_duplicate_candidates.csv").read_text().splitlines()[1] == "a,b,a,c,1,1,1"
