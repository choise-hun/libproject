"""게시물과 아바타 사진 저장소."""
import base64
import os
import re
import stat
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Protocol
from urllib.parse import unquote, urlsplit
from uuid import UUID, uuid4

from app.settings import Settings

_UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
_IMAGE = re.compile(rf"(?:avatars/)?{_UUID}/{_UUID}\.jpg")


def valid_image_path(path: str) -> bool:
    return _IMAGE.fullmatch(path) is not None


def avatar_object_path(avatar_url: str, owner_id: UUID) -> str | None:
    try:
        path = unquote(urlsplit(avatar_url).path)
    except ValueError:
        return None
    match = re.search(rf"/(avatars/{owner_id}/[0-9a-f-]{{36}}\.jpg)$", path)
    return match[1] if match else None


def avatar_url_contains_owner(avatar_url: str, owner_id: UUID) -> bool:
    return str(owner_id) in unquote(avatar_url).lower()


class PostImageStorage(Protocol):
    def put(self, path: str, data: bytes, content_type: str) -> None: ...

    def exists(self, path: str) -> bool: ...

    def public_url(self, path: str) -> str: ...

    def read(self, path: str, max_bytes: int) -> bytes | None: ...


class DiskPostImageStorage:
    def __init__(self, root: str, base_url: str):
        self.root = Path(root)
        self.base_url = base_url

    @contextmanager
    def _parent(self, path: str, *, create: bool = False) -> Iterator[tuple[int, str]]:
        if not valid_image_path(path):
            raise ValueError("invalid image path")
        *parts, name = path.split("/")
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        if create:
            self.root.mkdir(parents=True, exist_ok=True)
        fd = os.open(self.root, flags)
        try:
            for part in parts:
                if create:
                    try:
                        os.mkdir(part, mode=0o750, dir_fd=fd)
                    except FileExistsError:
                        pass  # 바로 아래에서 실제 디렉터리인지 확인한다.
                child = os.open(part, flags, dir_fd=fd)
                os.close(fd)
                fd = child
            yield fd, name
        finally:
            os.close(fd)

    def put(self, path: str, data: bytes, content_type: str) -> None:
        with self._parent(path, create=True) as (fd, name):
            temp = f".{uuid4()}.tmp"
            raw = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=fd)
            try:
                with os.fdopen(raw, "wb") as stream:
                    stream.write(data)
                    stream.flush()
                    os.fsync(stream.fileno())
                # rename은 기존 파일을 교체한다. 같은 디렉터리에 완성본만 원자적으로 연결한다.
                os.link(temp, name, src_dir_fd=fd, dst_dir_fd=fd, follow_symlinks=False)
            finally:
                os.unlink(temp, dir_fd=fd)

    def exists(self, path: str) -> bool:
        try:
            with self._parent(path) as (fd, name):
                info = os.stat(name, dir_fd=fd, follow_symlinks=False)
                if not stat.S_ISREG(info.st_mode):
                    raise OSError("not a regular image")
                return True
        except FileNotFoundError:
            return False

    def public_url(self, path: str) -> str:
        if not valid_image_path(path):
            raise ValueError("invalid image path")
        return f"{self.base_url}/api/v1/images/{path}"

    def read(self, path: str, max_bytes: int) -> bytes | None:
        try:
            with self._parent(path) as (fd, name):
                raw = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
                with os.fdopen(raw, "rb") as stream:
                    if not stat.S_ISREG(os.fstat(raw).st_mode):
                        raise OSError("not a regular image")
                    return stream.read(max_bytes + 1)
        except FileNotFoundError:
            return None


class MemoryPostImageStorage:
    """시험·키 미설정 환경용. 공개 주소는 저장한 바이트의 data URL(서버를 다시 켜면 사라진다)."""

    def __init__(self) -> None:
        self.files: dict[str, tuple[bytes, str]] = {}
        self._lock = threading.Lock()

    def put(self, path: str, data: bytes, content_type: str) -> None:
        with self._lock:
            self.files[path] = (data, content_type)

    def exists(self, path: str) -> bool:
        with self._lock:
            return path in self.files

    def public_url(self, path: str) -> str:
        with self._lock:
            stored = self.files.get(path)
        if stored is None:
            return f"memory://post-images/{path}"
        data, content_type = stored
        return f"data:{content_type};base64,{base64.b64encode(data).decode('ascii')}"

    def read(self, path: str, max_bytes: int) -> bytes | None:
        with self._lock:
            stored = self.files.get(path)
        return stored[0][:max_bytes + 1] if stored is not None else None


def build_post_storage(settings: Settings) -> PostImageStorage:
    if settings.post_image_dir and settings.public_api_url:
        return DiskPostImageStorage(settings.post_image_dir, settings.public_api_url)
    if settings.app_env in ("local", "test"):
        return MemoryPostImageStorage()
    raise ValueError("production에서는 POST_IMAGE_DIR과 PUBLIC_API_URL이 필요해요")
