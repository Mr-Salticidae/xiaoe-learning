"""access_token 获取与本地缓存。

接口:GET https://api.xiaoe-tech.com/token
- 参数 app_id / client_id / secret_key / grant_type=client_credential
- 有效期 7200s;剩余 >30min 复用同一 token
- 限频 10分钟100次;请求 IP 必须在白名单内
"""
import json
import time
from pathlib import Path

import requests

TOKEN_URL = "https://api.xiaoe-tech.com/token"
CACHE_PATH = Path(__file__).resolve().parent.parent / "data" / "token_cache.json"
REFRESH_MARGIN = 30 * 60  # 提前 30 分钟刷新


def get_access_token(auth: dict) -> str:
    cached = _read_cache()
    if cached and cached["expire_at"] - time.time() > REFRESH_MARGIN:
        return cached["access_token"]

    resp = requests.get(
        TOKEN_URL,
        params={
            "app_id": auth["app_id"],
            "client_id": auth["client_id"],
            "secret_key": auth["secret_key"],
            "grant_type": "client_credential",
        },
        timeout=15,
    )
    resp.raise_for_status()
    data = resp.json()
    # TODO: 按官方返回结构核对 access_token / expires_in 的层级(可能在 data 字段内)
    token = data["access_token"]
    expires_in = int(data.get("expires_in", 7200))
    _write_cache(token, time.time() + expires_in)
    return token


def _read_cache():
    if CACHE_PATH.exists():
        return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
    return None


def _write_cache(token: str, expire_at: float):
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    CACHE_PATH.write_text(
        json.dumps({"access_token": token, "expire_at": expire_at}),
        encoding="utf-8",
    )
