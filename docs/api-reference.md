# 小鹅通开放平台 — 接口参考

> 抓取自官方文档 https://api-doc.xiaoe-tech.com/ ,核对日期 **2026-06-12**。
> 接口可能随平台版本变化,上线前以官方文档为准。所有业务接口需先在「小鹅云控制台 → 权限集管理」申请对应权限(工作日约 2 小时审批)。

## 1. 获取 access_token

- **URL**: `GET https://api.xiaoe-tech.com/token`
- **参数**: `app_id`、`client_id`、`secret_key`、`grant_type=client_credential`
- **返回**: `access_token`、`expires_in`(7200 秒 / 2 小时)
- **频率限制**: 10 分钟 100 次;**请求 IP 必须在白名单内**
- **缓存策略**: 剩余有效期 >30 分钟时返回同一 token。**务必本地缓存**,过期前再刷新。
- 文档: https://api-doc.xiaoe-tech.com/api_list/get_access_token.html

## 2. 获取学习记录列表(按用户)

- **URL**: `POST https://api.xiaoe-tech.com/xe.user.learning.records.get/1.0.0`
- **参数**: `access_token`、`user_id`、`data.page`、`data.page_size`(默认 10,最大 50)、`data.agent_type`(1=PC/H5,10=SDK)
- **返回(每条记录)**: `resource_id`、`resource_type`(图文1/音频2/视频3/直播4)、`learn_progress`(0-100)、`stay_time`(秒)、`last_learn_time`、`is_finish`(1=完成)、`finished_at`、`max_learn_progress`、`created_at`;分页 `total`
- **频率限制**: 10 秒 1000 次 · 数据延迟 4-5 分钟
- 文档: https://api-doc.xiaoe-tech.com/api_list/user/get_learn_record.html

## 3. 获取指定资源学习记录(按资源,推荐主路径)

- **URL**: `POST https://api.xiaoe-tech.com/xe.user.leaning_record_by_resource.get/1.0.0`
- **参数**: `access_token`、`resource_id`、`data.list`(user_id 数组,≤100,**空数组=全部用户**)、`data.max_record`、`data.search_max_learn_progress`、`data.stay_time`、`page`、`page_size`(最大 100)
- **返回**: `learn_progress`、`max_learn_progress`、`is_finish`、`stay_time`(秒)、`last_learn_time`、`finished_at`、`resource_type`;分页 `page`/`page_size`/`total`
- **频率限制**: 10 秒 3000 次 · 数据延迟 4-5 分钟
- **优势**: 一个资源一次返回全部学员,比"按用户循环"高效得多
- 文档: https://api-doc.xiaoe-tech.com/api_list/user/get_learn_record_by_resource_id.html

## 4. 获取营期下用户学习情况(训练营)

- **URL**: `POST https://api.xiaoe-tech.com/xe.camp.user_progress/1.0.0`
- **参数**: `access_token`、`term_id`(营期ID)、`user_ids`(可选)
- **返回**: `task_sum_progress`(课程总进度)、`task_spend_total_time`(学习时长,秒)、`resource_complete_num`、`task_complete_num`、`exam_complete_num`、`exam_sum_score`、`clock_complete_num`、`user_join_time`、`term_complete_time`
- **频率限制**: 10 秒 3000 次 · 数据延迟 4-5 分钟
- 文档: https://api-doc.xiaoe-tech.com/api_list/user/get_camp_user_progress.html

## 5. 辅助接口(需上线前核对确切 URL/版本)

| 用途 | 文档页 |
|------|--------|
| 获取用户列表 2.0 | https://api-doc.xiaoe-tech.com/api_list/user/get_user_info_batch_2.html |
| 获取课程学员列表 | https://api-doc.xiaoe-tech.com/api_list/user/get_course_student_list.html |
| 组合课资源列表 4.0.0(取专栏内小节 id + 名称) | https://api-doc.xiaoe-tech.com/api_list/ (商品管理分类) |
| 用户管理总览 | https://api-doc.xiaoe-tech.com/api_list/user.html |

## 关键缺口:resource_id → 名称映射

学习记录接口只返回 `resource_id`,**不含课程/小节名称**。要输出"当前学到哪里(课程名称)",必须用**商品/组合课资源列表接口**先建立 `resource_id → 名称` 的映射表。这是上线前要补齐的一个确切接口。

## 学习时长口径注意

`stay_time` **不包含**:息屏播放、后台播放、投屏播放、悬浮窗播放。与后台展示的"学习时长"口径一致,但与"真实观看时间"会有差异,需向干系人说明。
