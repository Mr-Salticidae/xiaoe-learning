# 小鹅通学员学习数据采集

通过**小鹅通开放平台 API**,定时采集学员的学习数据,输出为表格(Excel),并入库留存历史快照。

## 采集指标

| 指标 | 来源 |
|------|------|
| 学习进度百分比(整体) | 学习记录聚合 / 训练营 `task_sum_progress` |
| 当前学到哪里(课程/小节名称) | `last_learn_time` 最大的资源,经 resource_id→名称 映射 |
| 每节课进度(看了多长 + 进度%) | 每条学习记录的 `stay_time`(秒)与 `learn_progress` |

## 快速开始

```bash
pip install -r requirements.txt
cp config.example.yaml config.yaml   # 填入 app_id / client_id / secret_key / 课程ID
python -m src.main
```

## 文档

- [完整搭建计划](docs/build-plan.md) — 架构、模块、里程碑、风险
- [接口参考](docs/api-reference.md) — 已核对的官方接口与字段(2026-06 抓取)

## 目录结构

```
xiaoe-learning/
├── config.example.yaml   # 配置模板(真实 config.yaml 不入库)
├── requirements.txt
├── src/                  # 源码
├── data/                 # SQLite 数据库 + token 缓存(不入库)
├── output/               # 导出的 Excel(不入库)
├── logs/                 # 运行日志(不入库)
└── docs/                 # 计划与接口文档
```
