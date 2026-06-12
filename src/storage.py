"""SQLite 入库:增量 upsert + 运行快照。

表:students / resources / learning_records / runs
增量:仅当本轮 last_learn_time 更晚时更新对应 (user_id, resource_id)。
TODO: 用 SQLAlchemy 定义模型并实现 upsert。
"""
