"""编排:认证 → 采集 → 计算 → 入库 → 导出。"""
from loguru import logger

from .auth import get_access_token
from .client import XiaoeClient
from .config import load_config


def run():
    cfg = load_config()
    token = get_access_token(cfg["auth"])
    client = XiaoeClient(token, cfg.get("rate_limit", {}).get("requests_per_second", 50))
    logger.info("token 就绪,开始采集")

    # TODO: M2-M4 按 docs/build-plan.md 实现
    #   1. build_resource_name_map -> 资源映射
    #   2. fetch_resource_records  -> 每小节全部学员记录
    #   3. transform 计算指标 -> storage 入库 -> export 导表
    raise NotImplementedError("采集主流程待实现,见 docs/build-plan.md 里程碑 M2")


if __name__ == "__main__":
    run()
