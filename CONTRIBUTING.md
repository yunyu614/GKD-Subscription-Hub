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
