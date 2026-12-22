# GKD 订阅中心

**查找社区订阅、核对来源说明、查看线路状态，并直接下载 GKD Android 安装包。**

GKD 订阅中心是一个独立的中文社区资源工作台。它整理公开的 GKD 第三方订阅项目和周边工具，提供订阅检索、来源审核、线路监测、候选发现、维护记录、数据导出与使用手册。

- **[打开 GKD 订阅中心](https://yunyu614.github.io/GKD-Subscription-Hub/)**
- **[GKD 应用下载中心](https://yunyu614.github.io/GKD-Subscription-Hub/download.html)**
- **[中文使用手册](https://yunyu614.github.io/GKD-Subscription-Hub/guide.html)**
- **[工具生态](https://yunyu614.github.io/GKD-Subscription-Hub/ecosystem.html)**

## 快速开始

1. 打开[本站 GKD 下载中心](https://yunyu614.github.io/GKD-Subscription-Hub/download.html)，选择正式版 APK 并直接下载。
2. 安装 GKD，按系统提示启用无障碍服务。
3. 返回订阅中心，检索并阅读订阅项目的用途、作者声明、许可证和行为提示。
4. 仅对已核验且允许展示导入入口的项目复制订阅地址，再到 GKD 中添加。
5. 初次使用建议先观察规则行为，不要一次性启用不熟悉的规则组。

GKD 默认不内置第三方规则。本站不会因为某个项目可访问、Star 数较高或最近有更新，就自动将它认定为安全、有效或获得再分发授权。

## 功能导航

首页新增「专项规则索引」，目前按上游作者公开 README 收录 **63 条去重后的应用级线索**，涵盖广告处理与搜索历史清理。每条线索的复制操作指向对应作者托管的整份原始订阅，并非单应用规则包；导入后可能同时覆盖该订阅中的其它应用。索引会显示来源版本日期：已超过 180 天的标记为较旧，作者未注明日期的标记为未知；这些标记只反映公开元数据，不代表规则安全或有效性。相同应用、用途和来源的重复映射已去重。


| 模块 | 页面 | 功能 |
|---|---|---|
| 工作台 | [订阅目录](https://yunyu614.github.io/GKD-Subscription-Hub/#catalog) | 搜索名称、作者、仓库和用途；按分类/状态筛选；查看详情与复制已核验入口 |
| 订阅详情 | [从目录进入项目详情](https://yunyu614.github.io/GKD-Subscription-Hub/#catalog) | 查看作者声明、许可、行为提示、来源信息和订阅线路 |
| 数据管理 | [候选审核](https://yunyu614.github.io/GKD-Subscription-Hub/candidates.html) | 查看自动发现线索、审核结论、排除原因和复审条件 |
| 数据管理 | [来源档案](https://yunyu614.github.io/GKD-Subscription-Hub/lineage.html) | 查看作者披露或人工核验的来源链，不对未披露关系作推断 |
| 数据管理 | [订阅对比](https://yunyu614.github.io/GKD-Subscription-Hub/compare.html) | 最多选择三个正式目录项目并排比较 |
| 数据管理 | [我的收藏](https://yunyu614.github.io/GKD-Subscription-Hub/favorites.html) | 添加/取消收藏、查看本地收藏项目 |
| 数据管理 | [收藏与数据迁移](https://yunyu614.github.io/GKD-Subscription-Hub/export.html) | 备份/恢复本地收藏，导出 JSON 与 CSV 数据 |
| 运行维护 | [运行状态](https://yunyu614.github.io/GKD-Subscription-Hub/status.html) | 分别查看订阅线路 HTTP 检查与上游仓库维护状态 |
| 运行维护 | [维护历史](https://yunyu614.github.io/GKD-Subscription-Hub/history.html) | 查看线路可用性、响应头、仓库推送与归档变化 |
| 运行维护 | [RSS 维护动态](https://yunyu614.github.io/GKD-Subscription-Hub/feed.xml) | 订阅公开维护事件 |
| GKD 工具 | [应用下载](https://yunyu614.github.io/GKD-Subscription-Hub/download.html) | 查看正式版、预览版、历史版本和 APK 资产，直达官方文件 |
| GKD 工具 | [使用手册](https://yunyu614.github.io/GKD-Subscription-Hub/guide.html) | 安装、订阅导入、规则管理、选择器、快照和隐私说明 |
| GKD 工具 | [工具生态](https://yunyu614.github.io/GKD-Subscription-Hub/ecosystem.html) | GKD 本体、快照审查、规则制作和社区工具索引 |

## GKD 下载说明

下载中心定期同步 GKD 官方 GitHub Releases 的版本元数据，并在本站展示版本号、发布时间、APK 文件名、架构标记、文件大小和可用的摘要信息。

- 用户在本站选择版本和 APK，不需要先进入 Releases 页面寻找安装包。
- 下载按钮直接指向对应的官方 Release APK 资产。
- APK 不由本站重新打包、修改或镜像托管。
- 如果官方发布暂时没有 APK 资产，页面会如实显示，不会伪造下载入口。
- Google Play 入口和本站中文安装说明也在下载中心提供。

## 收录、审核与检测边界

- 只整理公开项目元数据和作者公开发布的入口，不下载、修改或托管第三方规则文件。
- 只有核对订阅用途、公开入口和来源证据后，才考虑进入正式目录。
- 作者自用、明确限制传播、来源授权边界不清或已归档的项目，不提供订阅复制入口；其中高质量且作者明确禁止传播的项目可作 `restricted` 档案收纳，带「作者禁止传播 · 仅档案记录」特殊标注，不提供订阅入口、复制功能或仓库直链，也不计入可用入口数。
- 候选项目是待审核线索，不是推荐榜单；自动发现不会自动转正。
- 仓库许可证不自动覆盖整合进来的第三方规则；上游来源和再分发许可需要分别核对。
- HTTP 检测只用于观察线路可访问性，不下载或解析订阅正文，也不构成规则安全审计。
- 仓库归档、最近推送时间和订阅线路健康是不同事实，不应混为一个“安全评分”。

## 数据与自动化

- `data/sources.json`：正式目录及订阅来源元数据。
- `data/rules.json`：逐应用的专项规则索引（当前 63 条），仅保存公开元数据、来源版本日期与作者原始订阅链接，不复制规则正文。
- `status/status.json`：最近一次仓库与订阅线路检查结果。
- `status/candidates.json`：候选发现与人工审核记录。
- `status/history.json`：维护变化事件。
- `data/gkd-releases.json`：从官方 Releases 同步的 GKD 版本与 APK 资产清单。

GitHub Actions 负责定期检查订阅线路、发现候选、生成 RSS、同步 GKD 发布信息和部署网站。数据校验与浏览器测试用于防止结构和交互回归。

## 本地检查

```bash
python scripts/validate_data.py
python scripts/check_sources.py
python -m unittest discover -s tests -v
python scripts/build_feed.py
```

浏览器冒烟测试使用 Playwright Chromium；在本地运行前安装：

```bash
python -m pip install playwright
python -m playwright install chromium
```

## 反馈与贡献

欢迎提交新订阅线索、修正失效入口或补充作者公开声明。请尽量提供：

- 上游仓库地址；
- 作者公开发布的完整订阅入口及出处；
- 订阅用途与 ID；
- 许可证文件和传播限制；
- 已知默认启用范围与高影响操作。

请勿提交私有订阅地址、个人快照或未经授权转载的规则内容。

## 项目声明

本项目是独立社区索引，与 GKD 官方项目没有隶属或背书关系。GKD 应用及各订阅源的版权、许可和维护责任归其各自权利人。本站不保证任何第三方规则的安全性、准确性、有效性或兼容性。

官方项目：[GKD GitHub 仓库](https://github.com/gkd-kit/gkd) · [GKD 网站与文档](https://gkd.li/)


## 本机私藏链接

首页提供“本机私藏链接”区域，用于保存用户自己取得、且有权个人使用的 HTTPS 订阅地址。数据只写入当前浏览器的 localStorage，不会上传到仓库、状态接口或公开目录；只展示链接并提供复制/移除操作。作者明确禁止公开展示或传播的来源不会被预置到公开数据中；正式目录中的禁止传播档案仅记录名称与限制说明，不含任何订阅链接。


公开目录首页统计只计算状态为 listed、入口验证为 verified 且存在订阅 URL 的条目；候选、归档、待核验、作者禁止传播档案和本机私藏链接不计入可用公开入口数。目标数量不会通过镜像重复、重复订阅 ID 或未核验地址填充。 当前 27 条可复制公开入口中，22 条尚未找到明确许可证，页面以“许可证待核验”标记；另有 2 条带有非商业使用限制（1 条已声明 CC BY-NC-SA 4.0，1 条许可证待核验且作者声明仅限非商业使用）。可追溯的作者公开入口不等于取得规则再分发授权，本站只提供链接，不复制规则正文。

截至 2026-12-22，正式目录共 **37 条来源档案**：其中 **27 条**为入口已核验且可复制的公开订阅，另有 4 条待核验、2 条归档、4 条作者禁止传播档案（特殊标注、无入口无直链）。候选审核队列包含 **83 条**记录；候选数量不等于可用订阅数量，候选页仍不展示受限条目。禁止传播的高质量源仅作档案收纳，不以重复、镜像或未经许可的来源补数。
