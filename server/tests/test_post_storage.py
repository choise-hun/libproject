"""AK-8d: 디스크 사진 저장과 공개 읽기."""
import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.services.post_storage import MemoryPostImageStorage, build_post_storage
from app.settings import Settings


def settings(root):
    return Settings(app_env="test", database_url="postgresql+psycopg://localhost/test",
                    public_api_url="http://testserver", post_image_dir=str(root))


def test_memory_storage_exists_tracks_uploaded_paths() -> None:
    storage = MemoryPostImageStorage()
    path = "avatars/00000000-0000-4000-8000-00000000000a/11111111-1111-4111-8111-111111111111.jpg"
    other = "avatars/00000000-0000-4000-8000-00000000000a/22222222-2222-4222-8222-222222222222.jpg"

    assert storage.exists(path) is False
    storage.put(path, b"jpeg-bytes", "image/jpeg")
    assert storage.exists(path) is True
    assert storage.exists(other) is False


@pytest.mark.parametrize("prefix", ["", "avatars/"])
def test_disk_restart_and_errors(tmp_path, prefix, monkeypatch):
    path = f"{prefix}{uuid4()}/{uuid4()}.jpg"
    data = b"\xff\xd8\xfftest"
    config = settings(tmp_path)
    storage = build_post_storage(config)
    assert not storage.exists(path)
    assert storage.read(path, 3) is None
    storage.put(path, data, "image/jpeg")
    with pytest.raises(FileExistsError):
        storage.put(path, b"overwrite", "image/jpeg")
    assert list((tmp_path / path).parent.iterdir()) == [tmp_path / path]
    assert storage.read(path, 3) == data[:4]
    url = storage.public_url(path)
    assert url == f"http://testserver/api/v1/images/{path}"
    with TestClient(create_app(config)) as client:
        assert client.app.state.post_storage.exists(path)
        response = client.get(url)
        assert response.content == data
        assert response.headers["content-type"] == "image/jpeg"
        for bad in (url.replace(".jpg", "%2ejpg"), url.replace("/images/", "/images/%2e%2e/"),
                    url.replace("/images/", "/images/%252e%252e/"), url.replace(".jpg", ".txt")):
            assert client.get(bad).status_code == 404
        def fail(*args, **kwargs):
            raise OSError("disk failure")
        monkeypatch.setattr(os, "open", fail)
        assert client.get(url).status_code == 503


def test_traversal_and_symlinks(tmp_path):
    root = tmp_path / "images"
    root.mkdir()
    storage = build_post_storage(settings(root))
    owner, name = str(uuid4()), f"{uuid4()}.jpg"
    path = f"{owner}/{name}"

    def rejected(value):
        with pytest.raises((ValueError, OSError)):
            storage.put(value, b"x", "image/jpeg")
        with pytest.raises((ValueError, OSError)):
            storage.read(value, 100)
        with pytest.raises((ValueError, OSError)):
            storage.exists(value)

    for invalid in ("../"+path, "/"+path, "%2e%2e/"+path, path.replace("/", "%2f"),
                    "avatars/../"+path, path+"\n", "a/b.jpg", path+".tmp"):
        rejected(invalid)
    (root / owner).symlink_to(tmp_path)
    rejected(path)
    assert not (tmp_path / name).exists()
    (root / owner).unlink()
    (root / owner).mkdir()
    (tmp_path / name).write_bytes(b"outside")
    (root / path).symlink_to(tmp_path / name)
    rejected(path)
    assert (tmp_path / name).read_bytes() == b"outside"
