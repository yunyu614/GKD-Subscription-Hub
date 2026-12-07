# GKD Subscription Hub

> GKD 第三方订阅源导航、检索与可用性监测。

**Find · Verify · Subscribe**

本项目帮助用户发现 GKD 第三方订阅、了解各订阅的定位与维护状态，并快速找到作者公开发布的导入入口。

## 项目原则

- 只整理上游项目元数据和作者公开发布的链接，不复制、修改或托管第三方规则文件。
- 区分综合订阅、个人订阅、补充规则、订阅目录和历史项目。
- 未核实的订阅地址不猜测、不补全，标记为待核验。
- 尊重上游许可证、作者声明和传播限制。
- HTTP 可访问不代表规则安全、有效或兼容。

## 订阅源导航

| 项目 | 类型 | 当前目录状态 | 说明 |
|---|---|---|---|
| [aoguai/subscription](https://github.com/aoguai/subscription) | 综合订阅 | 已收录 | 使用前阅读上游 LICENSE 与 LEGAL.md |
| [ganlinte/GKD-subscription](https://github.com/ganlinte/GKD-subscription) | 综合订阅 | 已收录 | 以作者仓库发布的订阅地址为准 |
| [MengNianxiaoyao/gkd-subscription](https://github.com/MengNianxiaoyao/gkd-subscription) | 个人精简订阅 | 已收录 | 个人使用取向，覆盖范围可能不同 |
| [Adpro-Team/GKD_THS_List](https://github.com/Adpro-Team/GKD_THS_List) | 订阅目录 | 已收录 | 可用于继续发现其他订阅作者 |
| [Lin-arm/GKD_subscription](https://github.com/Lin-arm/GKD_subscription) | 社区续更项目 | 受限提示 | 上游 README 有传播限制声明；请先核对作者要求，本目录不提供直链 |
| [AIsouler/GKD_subscription](https://github.com/AIsouler/GKD_subscription) | 历史上游 | 历史项目 | 不作为活跃推荐源 |
| [Adpro-Team/GKD_subscription](https://github.com/Adpro-Team/GKD_subscription) | 第三方订阅 | 待复核 | 请以仓库当前状态及作者声明为准 |
| [lisrain/GKD_subscription](https://github.com/lisrain/GKD_subscription) | 个人补充订阅 | 待复核 | 请核对当前仓库维护状态 |
| [yanmuq/muqi_gkd](https://github.com/yanmuq/muqi_gkd) | 补充订阅 | 待核验 | 先查看规则范围和上游说明 |
| [LenorEric/GK-Lemon-D](https://github.com/LenorEric/GK-Lemon-D) | 补充订阅 | 待核验 | 先查看规则范围和上游说明 |
| [CKylinMC/gkd-rule-extras](https://github.com/CKylinMC/gkd-rule-extras) | 规则补充 | 待核验 | 额外规则项目，需确认是否提供可导入订阅 |
| [yandongxu0821/gkd_subscription_rules](https://github.com/yandongxu0821/gkd_subscription_rules) | 轻量补充订阅 | 待核验 | 以作者 README 为准 |

完整结构化索引见 [data/sources.json](data/sources.json)。

## 如何导入订阅

1. 打开订阅作者的上游仓库，阅读 README、许可证和使用限制。
2. 从作者公开发布页面复制订阅地址。
3. 在 GKD 中添加订阅并粘贴地址。
4. 先按需启用规则，观察误触、规则冲突和耗电情况。
5. 出现问题时关闭对应规则，并向原作者反馈。

自动点击规则可能影响应用操作。请只导入自己信任的来源，并谨慎启用规则。

## 状态定义

- `listed`：已收录，基本信息和来源已整理。
- `needs_review`：发现项目，但订阅地址或维护情况尚未核实。
- `archived`：项目已归档或停止维护。
- `restricted`：上游存在传播限制，不提供订阅直链。
- `broken`：订阅地址经多次检查仍不可用，需人工复核。

目录状态不是安全评级，也不代表上游作者认可本项目。

## 自动检查

本仓库包含轻量链接检测脚本：

```bash
python scripts/check_sources.py
```

GitHub Actions 每日运行，也支持手动触发。脚本只检查明确登记的仓库页和订阅 URL 的 HTTP 可用性，不下载或解析规则文件，也不判断规则质量。

## 贡献新订阅

欢迎通过 Issue 或 Pull Request 提交新来源。请提供：

- 上游仓库地址；
- 作者公开发布的订阅地址（如有）；
- 订阅类型和用途；
- 上游许可证及传播限制；
- 订阅地址的原始出处。

不要提交私有地址、未公开文件或未经授权转载的规则内容。新增来源请参考 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 相关链接

- [GKD 官方项目](https://github.com/gkd-kit/gkd)
- [GKD 官方网站](https://gkd.li/)
- [GKD 订阅模板](https://github.com/gkd-kit/subscription-template)
- [GKD 规则审查工具](https://i.gkd.li/)
- [GitHub gkd-subscription Topic](https://github.com/topics/gkd-subscription)
- [GitHub gkd Topic](https://github.com/topics/gkd)

## 免责声明

本项目仅提供公开项目导航和链接状态信息，不制作、不修改、不托管第三方订阅规则。规则的质量、兼容性、行为及使用后果由上游维护者和使用者自行判断。本目录不对任何订阅源作安全或效果保证。

如上游作者认为某条目不适合收录，请通过 Issue 联系维护者。
