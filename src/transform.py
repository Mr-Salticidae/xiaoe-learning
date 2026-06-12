"""字段映射与三大指标计算。"""


def seconds_to_hms(sec: int) -> str:
    h, rem = divmod(int(sec or 0), 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def overall_progress(records: list[dict]) -> float:
    """整体进度% = 已完成小节 / 总小节(专栏)。"""
    if not records:
        return 0.0
    finished = sum(1 for r in records if r.get("is_finish") == 1)
    return round(finished / len(records) * 100, 1)


def current_position(records: list[dict], name_map: dict[str, str]) -> str:
    """当前学到哪里 = last_learn_time 最大的资源名称。"""
    if not records:
        return ""
    latest = max(records, key=lambda r: r.get("last_learn_time") or "")
    return name_map.get(latest.get("resource_id"), latest.get("resource_id", ""))
