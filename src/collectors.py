"""数据采集:资源名称映射、按资源取学习记录、营期进度。"""
from .client import XiaoeClient

RESOURCE_RECORD = "xe.user.leaning_record_by_resource.get/1.0.0"
USER_RECORDS = "xe.user.learning.records.get/1.0.0"
CAMP_PROGRESS = "xe.camp.user_progress/1.0.0"


def fetch_resource_records(client: XiaoeClient, resource_id: str) -> list[dict]:
    """按资源拉全部学员的学习记录(data.list=[] 取所有用户),自动翻页。"""
    records, page = [], 1
    while True:
        data = client.post(
            RESOURCE_RECORD,
            {"resource_id": resource_id, "data": {"list": []}, "page": page, "page_size": 100},
        )
        batch = _extract_list(data)  # TODO: 按官方返回结构取列表与 total
        records.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return records


def fetch_camp_progress(client: XiaoeClient, term_id: str) -> list[dict]:
    data = client.post(CAMP_PROGRESS, {"term_id": term_id})
    return _extract_list(data)


def build_resource_name_map(client: XiaoeClient, column_id: str) -> dict[str, str]:
    """resource_id -> 名称。TODO: 接「组合课资源列表 4.0.0」,上线前核对确切 URL。"""
    raise NotImplementedError("待接入组合课资源列表接口")


def _extract_list(data: dict) -> list[dict]:
    # TODO: 根据真实返回结构调整取值路径
    return data.get("data", {}).get("list", []) if isinstance(data.get("data"), dict) else []
