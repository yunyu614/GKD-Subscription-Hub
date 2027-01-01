# 贡献指南

欢迎提交新的 GKD 订阅源、修正链接或补充项目资料。

## 新增来源前请确认

1. 仓库确实与 GKD 订阅或规则有关。
2. 订阅地址来自作者 README、Release 或公开发布页面，不猜测路径。
3. 已查看上游 LICENSE、README、LEGAL 等文件中的转载与传播限制。
4. Fork、CDN 镜像和同一订阅的不同分发地址不要登记成多个独立订阅。
5. 无法确认的信息标记为 `needs_review`，不要写成已验证。

## 数据字段

请编辑 `data/sources.json`，每条记录使用唯一 `id`，并填写名称、仓库、类别、类型、状态、订阅地址和核验来源。

状态允许值：`listed`、`needs_review`、`archived`、`restricted`、`broken`。

受限或归档项目不应添加可直接导入的订阅 URL。高质量且作者明确禁止传播的项目可作 `restricted` 档案收纳：`repository` 留空、`subscription_urls` 为空数组、`special_badges` 必须包含「作者禁止传播」与「仅档案记录」，并在说明中写清作者限制出处；此类档案不计入可用入口数。作者提出移除请求时，请及时提交 Issue 并停止传播争议链接。

## 收录与风险披露

- 只链接作者公开提供的导入入口，不复制、不镜像规则正文。
- 作者声明禁止传播、仅供本人学习使用或自用的项目不进入正式目录与候选；已有条目改记 `restricted` 档案（无仓库、无订阅链接），并在 `special_badges` 标注「作者禁止传播」「仅档案记录」。
- 公开入口清晰但未找到许可证的项目，`status` 可设为 `listed`，同时必须标注「许可证待核验」、`recommendation_status: caution` 与风险说明。
- 规则来自受限上游、或包含坐标点击、自动签到、自动点击等行为时，在 `review.risk_flags` 与 `source_chain_review` 中披露来源链与行为风险。
- `status/candidates.json` 只生成审核线索，不展示订阅直链、不自动转正；人工结论写在 `scripts/discover_candidates.py` 的审核表与排除集合中。
- 新增或修改来源后运行 `python3 scripts/validate_data.py`、`python3 -m unittest discover -s tests`，再运行 `scripts/check_sources.py` 刷新状态快照。
