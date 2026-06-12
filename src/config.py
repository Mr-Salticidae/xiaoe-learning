"""读取并校验 config.yaml。"""
from pathlib import Path
import yaml

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.yaml"


def load_config(path: Path = CONFIG_PATH) -> dict:
    if not path.exists():
        raise FileNotFoundError(
            f"未找到 {path};请复制 config.example.yaml 为 config.yaml 并填入凭证"
        )
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    for key in ("app_id", "client_id", "secret_key"):
        if not cfg.get("auth", {}).get(key):
            raise ValueError(f"config.yaml 缺少 auth.{key}")
    return cfg
