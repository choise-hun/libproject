"""환경 변수 읽기·검증. 필수 값이 없거나 잘못되면 서버는 시작하지 않는다."""

from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url

LOCAL_HOSTS = {"localhost", "127.0.0.1"}

# 개발용 CORS: 로컬 출처만(Expo 웹 개발 서버 http://localhost:8081 등). 정규식은 전체 일치로 검사돼
# http://localhost.evil.com 같은 출처는 통과하지 못한다. production에서는 CORS를 켜지 않는다.
# 같은 와이파이의 휴대폰·다른 PC가 http://192.168.x.x:8081 로 여는 경우를 위해 사설 IP 대역(10/8, 172.16/12,
# 192.168/16)도 허용한다 — 이 정규식은 local·test 환경에서만 쓰인다.
_OCTET = r"(25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)"
_PRIVATE_IP = rf"(10\.{_OCTET}|172\.(1[6-9]|2\d|3[01])|192\.168)\.{_OCTET}\.{_OCTET}"
LOCAL_ORIGIN_REGEX = rf"https?://(localhost|127\.0\.0\.1|{_PRIVATE_IP})(:\d+)?"
CORS_ENVS = {"local", "test"}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env",
        extra="ignore",
    )

    app_env: Literal["local", "test", "production"]
    database_url: str
    supabase_url: str = ""
    data4library_api_key: str = ""
    data4library_api_base_url: str = "http://data4library.kr/api"
    kakao_rest_api_key: str = ""  # 카카오 책 검색(REST API 키). 지도용 JavaScript 키와 다르다
    kakao_api_base_url: str = "https://dapi.kakao.com/v3/search"
    yes24_api_key: str = ""  # YES24 Open API 키(서버 전용, X-Api-Key 헤더)
    yes24_api_base_url: str = "https://apis.yes24.com/v1"
    supabase_client_id: str = ""
    public_api_url: str = ""
    post_image_dir: str = ""
    # 배포 웹 프런트엔드 출처(쉼표 구분). 비어 있으면 production에서 CORS를 켜지 않는다.
    cors_allowed_origins: str = ""

    @model_validator(mode="after")
    def _check_database_url(self) -> "Settings":
        try:
            host = make_url(self.database_url).host
        except Exception as exc:
            raise ValueError("DATABASE_URL 형식이 올바르지 않아요") from exc
        if self.app_env == "test" and host not in LOCAL_HOSTS:
            # 시험이 원격·운영 DB에 붙는 사고를 막는다(PROJECT.md §3-8)
            raise ValueError("APP_ENV=test에서는 localhost·127.0.0.1 DB만 쓸 수 있어요")
        self.supabase_url = self.supabase_url.strip().rstrip("/")
        if self.app_env == "production" and not self.supabase_url:
            raise ValueError("production에서는 SUPABASE_URL이 필요해요")
        self.supabase_client_id = self.supabase_client_id.strip()
        if self.supabase_url and not self.supabase_client_id:
            raise ValueError("SUPABASE_URL 설정 시 SUPABASE_CLIENT_ID가 필요해요")
        self.post_image_dir = self.post_image_dir.strip()
        self.public_api_url = self.public_api_url.strip().rstrip("/")
        if self.app_env == "production" or self.post_image_dir or self.public_api_url:
            if not self.post_image_dir:
                raise ValueError("POST_IMAGE_DIR이 필요해요")
            url = urlsplit(self.public_api_url)
            if self.app_env == "production" and url.scheme != "https":
                raise ValueError("production에서는 PUBLIC_API_URL에 HTTPS가 필요해요")
            if (url.scheme not in ("http", "https") or not url.hostname or url.username is not None
                    or url.query or url.fragment or url.path or any(c.isspace() for c in self.public_api_url)):
                raise ValueError("PUBLIC_API_URL에 API 서버 주소가 필요해요")
        return self


def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # 값은 환경 변수에서 읽는다
