# GKD Subscription Hub

> GKD 第三方订阅源导航、检索与可用性监测。

**Find · Verify · Subscribe**

本项目帮助用户发现 GKD 第三方订阅，了解订阅定位、作者声明和维护状态，并找到作者公开发布的导入入口。

## 在线导航

- [订阅目录](https://yunyu614.github.io/GKD-Subscription-Hub/)
- [候选发现](https://yunyu614.github.io/GKD-Subscription-Hub/candidates.html)
- [状态中心](https://yunyu614.github.io/GKD-Subscription-Hub/status.html)
- [维护历史](https://yunyu614.github.io/GKD-Subscription-Hub/history.html)
- [订阅对比](https://yunyu614.github.io/GKD-Subscription-Hub/compare.html)
- [项目指南](https://yunyu614.github.io/GKD-Subscription-Hub/guide.html)
- [来源关系](https://yunyu614.github.io/GKD-Subscription-Hub/lineage.html)
- [数据导出与收藏迁移](https://yunyu614.github.io/GKD-Subscription-Hub/export.html)
- [RSS 维护动态](https://yunyu614.github.io/GKD-Subscription-Hub/feed.xml)
- [GKD 工具与周边](https://yunyu614.github.io/GKD-Subscription-Hub/ecosystem.html)

在线导航：[https://yunyu614.github.io/GKD-Subscription-Hub/](https://yunyu614.github.io/GKD-Subscription-Hub/)。网站现包含订阅目录、候选发现、状态中心、维护历史、订阅对比、项目指南、来源关系、数据导出、RSS 和 GKD 工具索引。订阅目录支持搜索、分类筛选、维护状态筛选和链接状态展示，并提示订阅线路响应头是否发生变化；新增[维护历史页](https://yunyu614.github.io/GKD-Subscription-Hub/history.html)，可追踪线路状态及上游仓库元数据变化；仅对已核验的公开订阅入口提供「➕ 复制订阅地址」按钮；待核验、传播受限、已归档或来源授权边界不明的条目只提供上游仓库入口。页面顶部也提供「🌟 给导航项目点 Star」入口。数据源为 [data/sources.json](data/sources.json)。

## 2.1 移动端与候选复审更新

- 全站统一移动端响应式样式层，禁止页面级横向溢出；首页快捷分类改为换行布局。
- 全站统一五项底部导航，适配安全区域与窄屏；表单、卡片和详情页按手机宽度重排。
- 订阅对比增加手机纵向对比卡片，桌面端仍保留表格。
- 对 93 个候选仓库逐条复审分类；补查此前只有通用备注的 23 个 README，并复核 6 个待核验 / 易误分类项目。
- 新增 GKD 工具与周边页，单独展示规则制作、客户端、AI 辅助和目录平台，不混入订阅目录。

## 2.0 新增功能

- 状态中心：分别展示订阅线路 HTTP 状态与上游仓库维护元数据。
- 订阅对比：并排比较最多三个正式目录项目，不生成安全或质量评分。
- 来源关系：只展示作者公开披露或人工核验记录中明确的来源链，不推断未披露关系。
- 数据导出：支持目录、状态、历史、候选 JSON，目录 CSV，以及本地收藏备份 / 恢复。
- RSS：将公开维护历史生成为 `feed.xml`，仅包含元数据事件。
- 反馈 Issue：提供线路、仓库、作者声明、风险提示和来源关系的结构化反馈入口。

## 项目原则

- 只整理上游项目元数据和作者公开发布的链接，不复制、修改或托管第三方规则文件。
- 区分综合订阅、个人订阅、补充规则、订阅目录和历史项目。
- 未核实的订阅地址不猜测、不补全，标记为待核验。
- 尊重上游许可证、作者声明和传播限制；有明确传播限制的项目不提供导入直链。
- “入口已核验”仅表示订阅地址及其上游公开出处经过核对，不代表规则安全、有效或兼容。
- “推荐”是独立的人工标记；只有在项目定位、公开来源、授权边界、维护状态及已知行为提示经过复核后才会添加，不由自动发现或 HTTP 检测自动授予。
- 待核验、传播受限、归档及来源授权边界不清的条目可以保留仓库索引，方便用户自行查看作者原始说明；这类条目不提供站内复制订阅地址。
- HTTP 可访问不代表规则安全、有效或兼容。
- **项目许可证与规则数据许可分开审查**：聚合器、构建脚本或文档仓库标注 MIT / GPL，不代表其缓存、合并或引用的每一份上游规则都自动采用同一许可证；必须逐项核对上游来源及作者声明。若许可证明确限定仅适用于原创脚本和文档，不得把它扩张解释为上游规则的再分发授权。
- **规则片段不等于可导入订阅**：单个应用规则片段、无订阅元数据的 JSON5 文件、仅供本地粘贴的规则，不能仅因文件可公开访问就登记为远程订阅。至少应核对完整订阅结构、订阅 ID、版本、更新入口及作者公开的导入方式；缺少关键字段时保留为候选，不展示复制按钮。
- **高影响自动操作必须单独提示**：自动确认安装、自动授予/拒绝权限、自动触发激励视频或领取流程等行为，不应笼统标注为“去广告”。审核备注应说明实际点击对象、触发条件、默认启用状态及已知失效情况；未完成行为核验前不得标记推荐。

## 当前收录

当前正式目录共 **25 个项目**，包含综合订阅、个人订阅、补充规则、专项订阅及第三方目录。状态按上游公开信息和本站核验记录标注；“已核验入口”只表示确认了作者公开的订阅入口，不代表规则安全或效果保证。

| 项目 | 类型 | 状态 | 说明 |
|---|---|---|---|
| [ganlinte/GKD-subscription](https://github.com/ganlinte/GKD-subscription) | 综合订阅 | 已核验入口 · 推荐 | 默认仅启用开屏广告类规则 |
| [MengNianxiaoyao/gkd-subscription](https://github.com/MengNianxiaoyao/gkd-subscription) | 个人精简订阅 | 已核验入口 | 自用精简规则，默认仅启用开屏广告类规则 |
| [CKylinMC/gkd-rule-extras](https://github.com/CKylinMC/gkd-rule-extras) | 补充规则 | 已核验入口 | 补充规则，不替代综合订阅 |
| [Lin-arm/gkd-Rules](https://github.com/Lin-arm/gkd-Rules) | 个人订阅 | 已核验入口 | 以作者 README 为准，主要维护自用规则 |
| [AliusCode/GKD-subscription](https://github.com/AliusCode/GKD-subscription) | 个人订阅 | 传播受限 · 无直链 | 作者声明禁止在国内平台传播、仅供本人学习；继承自 AIsouler，许可边界需单独核验 |
| [YaChengMu/gkd_subscription_min](https://github.com/YaChengMu/gkd_subscription_min) | 个人订阅 | 传播受限 · 无直链 | 社区续更 Fork；作者声明禁止在国内平台传播，披露官方源 → AIsouler → Lin-arm 沿革 |
| [ghosttsm/gkd-rules](https://github.com/ghosttsm/gkd-rules) | 个人订阅 | 待核验 · 无直链 | 作者公开提供订阅 ID 860412；4 组全局规则默认启用，含自动拒绝多类权限申请；未找到明确许可证 |
| [VolcanoSAhrimp/gkd-rule](https://github.com/VolcanoSAhrimp/gkd-rule) | 个人订阅 | 已核验入口 | 以作者 README 为准 |
| [Ym-wei/GKD](https://github.com/Ym-wei/GKD) | 个人订阅 | 已核验入口 | README 提供 Raw 地址；未声明明确许可证 |
| [LenorEric/GK-Lemon-D](https://github.com/LenorEric/GK-Lemon-D) | 个人订阅 | 已核验入口 | 作者称为 id667 补充，部分策略更激进；未找到明确许可证 |
| [daze0515/my-gkd-rules](https://github.com/daze0515/my-gkd-rules) | QQ阅读专项订阅 | 已核验入口 | 仅覆盖 QQ阅读；含激励广告无视频兜底，会打开广告详情页；作者仅在本人设备测试 |
| [Hancard/SportsCampus-GKD-Rules](https://github.com/Hancard/SportsCampus-GKD-Rules) | 运动世界校园专项订阅 | 已核验入口 | 仅适配 7.3.93；远程订阅与本地粘贴二选一，导入前必须阅读作者的规则组说明 |
| [xiaobaiba999/skip-ad-subscription](https://github.com/xiaobaiba999/skip-ad-subscription) | 专项订阅 | 已核验入口 | Skip-Ad 官方 GKD 兼容订阅；注意与其他开屏规则重复 |
| [37-7/GKD-FuckSearchHistory](https://github.com/37-7/GKD-FuckSearchHistory) | 搜索历史清理专项 | 已核验入口 | 覆盖多款应用的搜索历史清理；含实验性坐标点击规则，部分默认关闭，未找到明确许可证 |
| [MarsGao/GkAndroidLabGKDCoupon](https://github.com/MarsGao/GkAndroidLabGKDCoupon) | 拼多多专项功能 | 已核验入口 | 领券签到自动化，不是广告拦截；注意默认开启规则及脚本任务模式互斥要求 |
| [Adpro-Team/GKD_THS_List](https://github.com/Adpro-Team/GKD_THS_List) | 订阅目录 | 导航目录 · 无直链 | 第三方订阅汇总入口，用于继续发现其他作者 |
| [yandongxu0821/gkd_subscription_rules](https://github.com/yandongxu0821/gkd_subscription_rules) | 补充规则 | 待核验 · 无直链 | 订阅地址、来源及授权信息仍需进一步核实 |
| [oklazeno/gkd-subscription](https://github.com/oklazeno/gkd-subscription) | 整合订阅 | 待复核 · 无直链 | 混合来源含未明确授权及传播限制内容，暂不提供直链 |
| [Lin-arm/GKD_subscription](https://github.com/Lin-arm/GKD_subscription) | 社区续更订阅 | 传播受限 · 无直链 | 作者明确禁止在中国境内平台传播 |
| [yanmuq/muqi_gkd](https://github.com/yanmuq/muqi_gkd) | 附加订阅 | 传播受限 · 无直链 | 作者明确禁止在中国境内平台传播 |
| [Antiwall/gkd-subs](https://github.com/Antiwall/gkd-subs) | 个人订阅 | 作者自用声明 · 无直链 | README 声明仅供本人学习使用 |
| [cjy0812/Ling033_GKD_Rules](https://github.com/cjy0812/Ling033_GKD_Rules) | 个人订阅 | 传播受限 · 无直链 | 作者声明禁止在国内平台传播 |
| [AIsouler/GKD_subscription](https://github.com/AIsouler/GKD_subscription) | 历史订阅 | 已归档 · 无直链 | 仓库已归档，且 README 声明禁止在国内平台传播 |
| [Adpro-Team/GKD_subscription](https://github.com/Adpro-Team/GKD_subscription) | 历史订阅 | 已归档 · 无直链 | 项目已停止维护并归档 |
| [lisrain/GKD_subscription](https://github.com/lisrain/GKD_subscription) | 历史订阅 | 已归档 · 无直链 | 仓库已归档，仅保留历史索引 |

完整结构化索引见 [data/sources.json](data/sources.json)。

## 如何导入订阅

1. 在在线导航中搜索或筛选订阅源，先阅读项目说明及作者的使用限制。
2. 点击对应线路的「➕ 复制订阅地址」按钮。
3. 打开 GKD，进入「订阅」页面，点击右下角「+」并粘贴地址。
4. 导入后先检查规则开关，再按需启用；留意误触、规则冲突和耗电情况。
5. 出现问题时关闭对应规则，并向原作者反馈。

特别提示：MarsGao 拼多多领券签到订阅不是广告拦截规则。其作者 README 明确要求在脚本任务模式下关闭本订阅中重叠的点击规则；不要与其他拼多多自动点击订阅盲目叠加。

特别提示：ghosttsm 自建规则包含默认启用的全局权限处理组，会自动拒绝通知、蓝牙、剪切板、通讯录、悬浮窗及定位等权限申请，可能影响应用正常功能。本站因未找到明确许可证，仅保留上游仓库入口，不提供订阅复制地址。

另外，AliusCode 与 YaChengMu 两个条目的上游 README 均明确声明禁止在国内平台传播，因此本站只保留仓库入口，不提供订阅直链；用户应先阅读作者原始说明。\n\n自动点击规则可能影响应用操作。请只导入自己信任的来源，并谨慎启用规则。不同订阅可能存在重复规则或相同订阅标识，避免盲目叠加。

## 状态定义

- `listed`：订阅入口来自上游公开说明，已核验其公开出处；仅此类且有登记订阅 URL 的条目提供站内复制，不代表安全评级。
- `recommendation_status: recommended`：仅在人工审核后明确标记推荐；未标记推荐的条目不应理解为本站推荐。
- `needs_review`：发现项目，但订阅地址、维护情况或授权尚未核实。
- `archived`：项目已归档或被可靠目录标记为停止维护。
- `restricted`：上游存在传播限制，不提供订阅直链。
- `broken`：登记链接经多次检查仍不可用，需人工复核。

## 自动发现候选

GitHub Actions 每周运行多组 GitHub 仓库搜索，覆盖 `topic:gkd-subscription`、`topic:gkd-rules`、`topic:gkd`，以及 GKD 订阅 / 规则相关的中英文 README 关键词；另有少量人工补充种子，用于弥补搜索排序遗漏。结果按仓库去重，并在每条候选中保留 `discovery_sources`，可追溯命中的搜索条件或人工线索。自动流程会排除已收录、归档和低相关仓库；传播限制或来源授权边界不清的项目保留为“传播 / 来源限制”候选，只提供上游仓库入口，不展示订阅直链。候选数据写入 [status/candidates.json](status/candidates.json)，可在[候选审核页](https://yunyu614.github.io/GKD-Subscription-Hub/candidates.html)检索查看。自动相关度只用于分流，不代表订阅有效、规则安全或获得转载授权；候选仍需人工核对 README、真实订阅入口、订阅 ID、许可证、作者声明和上游来源。脚本只检索仓库元数据，不下载或解析规则文件，不自动将候选写入正式目录。

## 自动检查

本仓库包含轻量链接检测脚本：

```bash
python scripts/check_sources.py
```

GitHub Actions 每日运行，也支持手动触发。脚本只检查明确登记的仓库页和订阅 URL 的 HTTP 可用性，不下载或解析规则文件，也不判断规则质量。检测结果见 [status/status.json](status/status.json)，元数据变化记录见 [status/history.json](status/history.json) 与[在线维护历史页](https://yunyu614.github.io/GKD-Subscription-Hub/history.html)。历史最多保留最近 500 条变化事件，仅记录仓库维护元数据、HTTP 状态及 HEAD 响应头，不保存规则文件内容。同时通过 GitHub API 记录上游仓库归档状态、最近推送时间、Star 数等元数据；超过 180 天未推送仅作为维护观察提示，不自动判定停止维护。对订阅地址记录连续失败次数，连续故障需人工复核后再调整正式目录。 对订阅 URL 额外发送 HTTP HEAD 请求，只记录 ETag、Last-Modified、Content-Length 等响应头并与上次结果比较，用于提示上游可能发生变化；不会读取、下载、解析或保存订阅规则内容。部分 CDN 不支持 HEAD 或不返回这些字段时会显示不可用，不能据此认定订阅没有更新。在线导航可按线路正常、上游可能有更新、线路故障、长期未推送和仓库已归档筛选。

## 贡献新订阅

欢迎通过 Issue 或 Pull Request 提交新来源。请提供上游仓库、作者公开发布的订阅地址、订阅类型、许可证及传播限制、订阅地址原始出处。不要提交私有地址、未公开文件或未经授权转载的规则内容。新增来源请参考 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 相关链接

- [GKD 官方项目](https://github.com/gkd-kit/gkd)
- [GKD 官方网站](https://gkd.li/)
- [GKD 订阅模板](https://github.com/gkd-kit/subscription-template)
- [GKD 规则审查工具](https://i.gkd.li/)
- [GitHub gkd-subscription Topic](https://github.com/topics/gkd-subscription)
- [Adpro-Team 第三方订阅汇总](https://github.com/Adpro-Team/GKD_THS_List)

## 免责声明

本项目仅提供公开项目导航和链接状态信息，不制作、不修改、不托管第三方订阅规则。规则质量、兼容性、行为及使用后果由上游维护者和使用者自行判断。本目录不对任何订阅源作安全或效果保证。

如上游作者认为某条目不适合收录，请通过 Issue 联系维护者。


## 首页分类导航

首页提供横向分类快捷入口，并按项目实际分类分区展示：

- **核心订阅**：综合订阅、个人精简订阅、整合订阅。
- **专项订阅**：针对特定应用或使用场景的专项订阅。
- **个人订阅**：个人维护者发布的订阅。
- **补充规则**：补充规则与附加订阅，不应默认视为综合订阅的替代品。
- **目录与历史**：第三方订阅目录及历史项目索引。

分类以 `data/sources.json` 中记录的 `category` 字段为依据。待核验、传播受限、已归档等属于审核或维护状态，不作为订阅类型；这些项目仍会保留对应状态提示，且不会因分类展示而获得额外导入入口。

## 订阅源质量与风险提示

在线导航为每个条目展示结构化审核提示，包括许可证状态、作者传播限制、来源透明度及已知自动化行为提示，并可按风险类型筛选。提示依据目录当前核验到的上游 README、LICENSE、作者声明和维护记录整理，具体证据说明随条目展示。

- **已声明许可证**：仅表示上游仓库存在相应许可证信息，不代表规则内容经过安全审计，也不自动证明所有整合来源均获授权。
- **未找到明确许可证**：表示当前核验记录未发现明确授权文件；不等于项目违法，但不应据此推定允许转载、修改或再分发。
- **作者传播限制**：尊重上游明确声明，不展示受限订阅直链。
- **行为提示**：例如实验性坐标点击、默认启用范围较广等，提示潜在误触或操作影响，不构成对规则文件的静态或动态安全检测。
- **来源/维护待核验**：表示来源链、订阅地址或维护信息仍需人工确认。

风险提示不是安全评分。项目不会下载、解析或托管第三方规则文件，也不会宣称任何订阅“安全认证”或“绝对安全”。结构化审核信息保存在 [data/sources.json](data/sources.json) 的 `review` 字段中。详情页仅在核验到具体许可证文件或作者明确的 License 声明后提供对应直达链接；混合来源项目会单独说明各来源许可边界，不将整合仓库的单一说明视为全部规则的统一授权。作者 README 声明入口与许可证入口分开呈现。


首页已重新设计为响应式目录布局，并提供独立订阅源详情页：每个项目可查看授权状态、作者声明、风险提示、订阅线路、最近检测和该项目的维护历史。详情页示例入口：[source.html](https://yunyu614.github.io/GKD-Subscription-Hub/source.html?id=aoguai)。


## 来源链核验与授权边界

目录详情页对部分项目增加了结构化“来源链核验”记录，记录上游公开 README、LICENSE 与作者声明中明确披露的规则来源、项目角色、许可证状态及本目录处理方式。

- **整合订阅**：逐项记录作者公开披露的上游来源；若存在未声明许可证、作者传播限制或整体授权关系不清，保持待审核，不提供导入直链。
- **第三方订阅目录**：目录自身的许可证仅适用于其自身受许可的目录内容，不自动延伸到目录所列的第三方订阅。
- **未披露来源链**：仅表述“在已检查的公开说明中未发现整合声明”，不将其等同于已完成逐条规则溯源。
- **传播限制**：按作者公开声明保守处理；不因某一整合仓库提供公开下载链接，就推定所有上游作者均已授权。
- **审查边界**：仅整理公开元数据与证据链接，不下载、复制或托管第三方规则文件；来源链核验不是法律意见，也不是规则安全、有效性或兼容性认证。

详情页记录的核验日期为记录生成日期。上游声明、许可证和来源结构可能变化，应以作者当前仓库文件为准。
