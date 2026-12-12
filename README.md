<div align="center">

# GKD 订阅索引

**查找社区订阅 · 查看来源说明 · 检查线路状态**

一个面向 GKD 用户的中文社区目录。把订阅、本体安装、使用说明、候选审核与维护状态放在同一个入口。

[打开网站](https://yunyu614.github.io/GKD-Subscription-Hub/) · [安装与使用手册](https://yunyu614.github.io/GKD-Subscription-Hub/guide.html) · [工具生态](https://yunyu614.github.io/GKD-Subscription-Hub/ecosystem.html)

</div>

---

## 先安装 GKD\n\n[打开本站 GKD 下载中心](https://yunyu614.github.io/GKD-Subscription-Hub/download.html)：直接查看正式版、预览版、历史 APK 和文件架构信息，下载按钮直达官方 APK 资产。

GKD 是 Android 自动点击应用，基于无障碍能力、选择器和订阅规则工作。**GKD 默认不内置第三方规则**，安装应用后需要自行添加可信订阅。

- [在本站 GKD 下载中心直接下载 APK](https://yunyu614.github.io/GKD-Subscription-Hub/download.html)
- [Google Play 安装](https://play.google.com/store/apps/details?id=li.songe.gkd)
- [在本站阅读完整中文安装与使用手册](https://yunyu614.github.io/GKD-Subscription-Hub/guide.html#install)

> 本站定期同步官方 Release 元数据，在本站展示版本和 APK 资产并提供直链下载；文件仍由官方发布，不重新打包、不镜像托管。

## 网站导航

| 页面 | 用途 |
|---|---|
| [订阅目录](https://yunyu614.github.io/GKD-Subscription-Hub/) | 搜索订阅、按类型筛选、查看说明并复制已核验的公开入口 |
| [运行状态](https://yunyu614.github.io/GKD-Subscription-Hub/status.html) | 查看订阅线路 HTTP 状态、仓库归档状态与最近推送时间 |
| [候选项目](https://yunyu614.github.io/GKD-Subscription-Hub/candidates.html) | 查看尚未收录项目及逐项审核理由 |
| [GKD 应用下载](https://yunyu614.github.io/GKD-Subscription-Hub/download.html) | 在本站查看正式版、历史版本与 APK 直链下载 |\n| [使用手册](https://yunyu614.github.io/GKD-Subscription-Hub/guide.html) | 安装、添加订阅、规则管理、选择器、快照与隐私说明 |
| [工具生态](https://yunyu614.github.io/GKD-Subscription-Hub/ecosystem.html) | GKD 本体、快照审查、规则制作与社区工具 |
| [订阅对比](https://yunyu614.github.io/GKD-Subscription-Hub/compare.html) | 对比正式目录中的订阅定位与公开信息 |
| [维护历史](https://yunyu614.github.io/GKD-Subscription-Hub/history.html) | 查看上游仓库与线路变化记录 |
| [数据导出](https://yunyu614.github.io/GKD-Subscription-Hub/export.html) | 导出目录、状态和候选数据 |

## 收录与审核原则

- 只整理公开项目元数据和作者公开发布的入口，不下载、修改或托管第三方规则文件。
- 只有确认订阅用途、公开入口和来源证据的项目才进入正式目录。
- 传播受限、作者自用、来源授权边界不清或已归档的项目，不提供订阅复制入口。
- 候选项目是待审核线索，不是推荐列表；自动发现不会自动转正。
- HTTP 请求成功只表示线路在检测时可访问，不代表规则安全、有效或兼容。
- 仓库许可证不自动覆盖整合进来的第三方规则；来源链和再分发许可必须分别核对。
- 对自动权限处理、自动确认、坐标点击、领取奖励等高影响行为单独提示，不用“去广告”概括其实际行为。

## 候选审核

候选库按审核结论组织，不按 Star 数做推荐排名。每条记录提供项目地址、发现线索、复审结论和理由。审核结论主要分为：

- **不符合独立订阅源条件**：例如官方模板、客户端、规则编辑器、自动化流水线或纯镜像工具。
- **传播 / 来源授权受限**：作者明确限制传播，或整合内容的上游授权证据不足。
- **证据不足**：缺少明确订阅入口、订阅标识、许可证或必要的作者说明。

只有在来源、授权、入口和维护信息达到审核门槛后，才会考虑纳入正式目录。

## 状态检测范围

自动检查会访问登记的仓库页面和订阅 URL。订阅 URL 使用 HTTP HEAD 请求并记录响应状态及可用响应头；不下载或解析订阅内容。仓库维护状态参考公开的归档标记、最近推送时间等元数据。检测结果只用于维护观察，不构成安全审计。

## 本地运行检查

- `python scripts/check_sources.py`
- `python scripts/validate_data.py`
- `python -m unittest discover -s tests`

## 反馈与贡献

欢迎提交新订阅线索、修正失效链接或补充作者公开声明。请提供上游仓库地址、作者公开发布的完整订阅入口及出处、订阅用途与 ID、许可证和传播限制、已知默认启用范围与高影响操作。

请勿提交私有订阅地址、个人快照或未经授权转载的规则内容。

## 声明

本项目是独立社区索引，与 GKD 官方项目没有隶属或背书关系。GKD 应用及各订阅源的版权、许可和维护责任归其各自权利人。本站不保证任何第三方规则的安全性、准确性、有效性或兼容性。

官方项目：[gkd-kit/gkd](https://github.com/gkd-kit/gkd) · [GKD 网站](https://gkd.li/)
