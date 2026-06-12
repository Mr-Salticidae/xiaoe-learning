"""统一 API 请求封装:注入 token、限流节流、指数退避重试。"""
import time

import requests
from tenacity import retry, stop_after_attempt, wait_exponential

BASE = "https://api.xiaoe-tech.com"


class XiaoeClient:
    def __init__(self, token: str, requests_per_second: int = 50):
        self.token = token
        self._min_interval = 1.0 / max(requests_per_second, 1)
        self._last_call = 0.0

    def _throttle(self):
        wait = self._min_interval - (time.time() - self._last_call)
        if wait > 0:
            time.sleep(wait)
        self._last_call = time.time()

    @retry(stop=stop_after_attempt(5), wait=wait_exponential(multiplier=2, max=30))
    def post(self, path: str, payload: dict) -> dict:
        self._throttle()
        body = {"access_token": self.token, **payload}
        resp = requests.post(f"{BASE}/{path}", json=body, timeout=20)
        resp.raise_for_status()
        data = resp.json()
        # TODO: 校验 data['code'];限流/超时码抛异常以触发重试,业务错误直接失败
        return data
