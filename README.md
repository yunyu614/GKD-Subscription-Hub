# GKD-Subscription-Hub · GKD 订阅精选与本体下载工作台

> 精选高活跃、防冲突的 GKD 第三方规则订阅与官方本体下载中心，支持 jsDelivr / GHProxy 加速线路切换、手机一键唤起 GKD 导入与实时测速。

在线访问：**[https://yunyu614.github.io/GKD-Subscription-Hub/](https://yunyu614.github.io/GKD-Subscription-Hub/)**

---

## 收录原则

- 只链接作者公开提供的导入入口，不复制、不镜像、不托管规则文件。
- 作者明确禁止传播、仅供本人学习使用的项目，不进入正式目录也不展示入口；仅以 `restricted` 档案记录说明原因，不提供仓库或订阅链接。
- 公开提供入口但未找到许可证的项目，以 `caution` +「许可证待核验」风险提示收录，并披露行为风险与上游来源链，不默认推荐。
- 自动发现候选（`status/candidates.json`）只作审核线索，不展示订阅直链，不会自动转正；人工复核后才进入正式目录。

## 当前规模（2027-01-02 复核）

- 来源记录 **43** 条：可用公开入口 **34** 条、仅档案记录 **5** 条、待核验 **4** 条。
- 2027-01-02 复核新增 7 个公开入口清晰的订阅：轻点·GKD 广告规则、joj-boop 国内广告规则、huang5307 自定义规则、nishishuine 两倍速、山泉 GKD 订阅、番茄免费小说去广告、fengxuewu 自动打卡。
- 自动发现检索词扩充至 24 条，并新增人工审核与排除清单；候选数量见 [status/candidates.json](status/candidates.json)。
- 状态数据见 [status/status.json](status/status.json)，变更历史见 [status/history.json](status/history.json)。

## V2 全面重构亮点

- **订阅精选与筛减**：剔除已归档失效源（`adpro-team`、`lisrain`）；**AIsouler GKD 订阅**因作者声明「禁止在国内平台传播 / 仅供本人学习使用」且仓库已停止维护，已从正式入口转为 `restricted` 仅档案记录（无仓库直链、无订阅地址）。
- **手机端一键唤起 GKD 导入**：支持 `gkd://import?url=...` 直达导入，全站默认优先切换 **jsDelivr CDN**，并支持一键切 **GHProxy 加速** 与浏览器实时测速。
- **防冲突黄金组合**：内置「极简开屏跳过」「日常全能主力」「小米 HyperOS 专属」三套防冲突组合，避免多条综合订阅重叠导致误触与耗电。
- **GKD 官方本体下载中心**：每日自动同步 `gkd-kit/gkd` 官方 Releases，提供正式版 / 测试版 APK 直链与加速镜像。
- **极简原生架构**：单一零依赖设计系统（`assets/hub.css` + `assets/hub.js`），支持深浅色切换、并排对比与收藏批量导出。

## 项目结构

```
index.html             单页应用（发现 / 下载 / 对比 / 收藏 / 指南 / 状态）
assets/hub.css         设计系统与样式
assets/hub.js          应用逻辑
data/sources.json      正式来源目录（含审核字段）
data/rules.json        补充规则索引
data/gkd-releases.json 官方本体版本缓存
status/status.json     链接与仓库状态快照
status/history.json    状态变更历史
status/candidates.json 自动发现候选与人工审核记录
scripts/               校验、探测、发现、构建脚本
tests/                 单元测试
```

## 维护命令

```bash
python3 scripts/validate_data.py
python3 -m unittest discover -s tests
python3 scripts/check_sources.py        # 需 GITHUB_TOKEN
python3 scripts/discover_candidates.py  # 需 GITHUB_TOKEN，仅生成候选
python3 scripts/build_feed.py
```

## 许可证

[MIT License](LICENSE)
