# 小鹅通学员学习数据采集 — 完整搭建计划

立项日期:2026-06-12 · 路线:**开放平台 API + 定时自动跑 + 入库 + 导表**

---

## 1. 目标与范围

定时(每日/每周)从小鹅通开放平台采集指定课程/营期下所有学员的学习数据,计算三项核心指标并以表格输出,同时入库留存历史快照。

**交付指标**
1. 学习进度百分比(整体)
2. 当前学到哪里(课程/小节名称)
3. 每节课进度(每节学习时长 + 进度%)

**非目标(本期不做)**:学员答题明细、打卡内容、直播观看回放分析。

---

## 2. 总体架构

```
┌──────────┐  ┌───────────┐  ┌────────────┐  ┌───────────┐  ┌──────────┐
│ 认证 auth │→│ 采集 collect│→│ 处理 transform│→│ 入库 storage│→│ 导出 export│
│ token缓存 │  │ 分页+限流   │  │ 字段映射+计算 │  │ 增量+快照   │  │ Excel双表 │
└──────────┘  └───────────┘  └────────────┘  └───────────┘  └──────────┘
      ↑              ↑                                              ↓
 IP白名单内      重试+断点续传                          Windows 任务计划程序定时
```

**核心决策:先入库,再导表。** 量大 + 定时,直连接口每次全量会触发限流也看不到趋势。入库后支持增量拉取(只取 `last_learn_time` 更新的记录)和历史对比。

---

## 3. 数据流(主路径)

采用**按资源维度**采集(接口 3,空数组取全部学员,效率最高):

```
1. 解析配置目标(专栏ID / 营期ID)
2. 建立 resource_id → 名称 映射
   · 专栏:调「组合课资源列表」拿到所有小节 id + 名称
3. 逐个小节调「指定资源学习记录」(data.list=[] 取全部学员, page_size=100 翻页)
   → 得到 每学员 × 每小节 的 stay_time / learn_progress / last_learn_time / is_finish
4. 训练营目标:调「营期用户学习情况」拿 task_sum_progress / task_spend_total_time
5. transform 计算三大指标 → storage 入库 → export 导出 Excel
```

> 备选路径:按用户维度(接口 2,`xe.user.learning.records.get`)。学员数远少于小节数时更省调用,作为可切换策略保留。

---

## 4. 指标计算口径

| 指标 | 算法 |
|------|------|
| **整体进度%** | 专栏:`已完成小节数 / 总小节数`(或各小节 learn_progress 平均);训练营直接用 `task_sum_progress` |
| **当前学到哪里** | 该学员所有记录中 `last_learn_time` 最大的 `resource_id`,经映射表转成名称 |
| **每节课进度** | 每条记录 `stay_time`(秒 → 时:分:秒)+ `learn_progress`% |

`stay_time` 不含息屏/后台/投屏/悬浮窗播放(见接口参考),需向干系人说明口径。

---

## 5. 模块拆解(src/)

| 文件 | 职责 |
|------|------|
| `config.py` | 读取 `config.yaml`,校验必填项 |
| `auth.py` | 获取/缓存 access_token,过期自动刷新(剩余 >30min 复用) |
| `client.py` | 统一 API 请求封装:注入 token、限流节流、`tenacity` 指数退避重试、错误码处理 |
| `collectors.py` | 三类采集器(资源映射 / 资源学习记录 / 营期进度)+ 分页 + 断点游标 |
| `transform.py` | 字段映射、单位换算、三大指标计算 |
| `storage.py` | SQLAlchemy 模型 + SQLite,增量 upsert,每次运行写一份快照(run_id + 时间戳) |
| `export.py` | pandas + openpyxl 导出汇总表 / 明细表,样式 + 冻结首行 |
| `main.py` | 编排全流程,记录日志与运行统计 |

---

## 6. 输出表格设计

**汇总表**(每学员一行)

| 学员昵称 | 学员ID | 课程 | 整体进度% | 当前学到 | 已学时长合计 | 最后学习时间 |

**明细表**(每学员每节一行)

| 学员昵称 | 学员ID | 课程 | 小节名称 | 该节进度% | 该节学习时长 | 是否完成 | 最后学习时间 |

文件名:`学习数据_{课程名}_{YYYYMMDD_HHmm}.xlsx`(两表为同一工作簿的两个 sheet)。

---

## 7. 数据库表(SQLite)

- `students(user_id PK, nickname, …)`
- `resources(resource_id PK, column_id, name, seq, resource_type)`
- `learning_records(user_id, resource_id, stay_time, learn_progress, is_finish, last_learn_time, run_id, fetched_at)` — 联合主键 (user_id, resource_id)
- `runs(run_id PK, started_at, finished_at, target, fetched_count, error_count)`

增量:记录上次每个 (user, resource) 的 `last_learn_time`,本轮只更新更晚的。

---

## 8. 稳健性与限流

- **限流**:资源学习记录 10秒3000次、学习记录列表 10秒1000次、token 10分钟100次。配置层设保守 QPS(默认 50/s)。
- **重试**:`tenacity` 指数退避,针对限流/超时错误码;非临时错误(权限、参数)直接失败并记录。
- **断点续传**:每翻完一页即入库 + 落游标,中断后从游标续跑。
- **token**:IP 白名单 + 本地缓存,绝不每请求换 token。
- **日志**:`loguru` 输出到 `logs/`,记录每轮拉取量、失败项、耗时。

---

## 9. 定时调度(Windows)

用**任务计划程序(Task Scheduler)**调 `python -m src.main`,比常驻进程可靠:

```powershell
schtasks /create /tn "XiaoeLearningSync" /tr "E:\xiaoe-learning\.venv\Scripts\python.exe -m src.main" /sc DAILY /st 06:00 /sd 2026/06/12
```

(实际工作目录用 `/rl` 与启动目录配置,或包一层 `run.bat`。)

---

## 10. 里程碑

| 阶段 | 内容 | 产出 |
|------|------|------|
| M0 立项 ✅ | 目录结构、接口调研、计划、git 仓库 | 本仓库 |
| M1 打通认证 | 申请权限集 + IP 白名单,跑通 token + 1 个接口 | `auth.py`/`client.py` 可用 |
| M2 采集闭环 | 资源映射 + 资源学习记录,单课程跑通 | 拿到原始数据 |
| M3 计算+导表 | 三大指标 + Excel 双表 | 第一份可用表格 |
| M4 入库+增量 | SQLite + 增量 + 快照 | 可重复运行 |
| M5 定时+稳健 | 任务计划 + 限流 + 重试 + 日志 | 自动化上线 |

**当前阻塞 M1 的前置项(需你处理)**:
1. 在小鹅云控制台申请「用户/学习数据/商品」相关权限集
2. 配置服务器/本机出口 IP 到 token 白名单
3. 提供 `app_id` / `client_id` / `secret_key`

---

## 11. 风险

| 风险 | 影响 | 应对 |
|------|------|------|
| `resource_id → 名称` 映射缺确切接口 | "当前学到哪里"无名称 | M2 前核对组合课资源列表接口的确切 URL/版本 |
| 学习时长口径(不含投屏等) | 与"真实观看"有差 | 文档说明,必要时叠加日学习接口校准 |
| IP 白名单 / 权限审批耗时 | 阻塞开发 | 立项即提交申请 |
| 数据 4-5 分钟延迟 | 非实时 | 定时任务无影响,文档注明 |
| 接口版本变更 | 字段失效 | 关注[更新日志](https://api-doc.xiaoe-tech.com/log.html),client 层集中处理 |
