#!/usr/bin/env python3
"""Discover GKD subscription repositories as review-only candidates.

Searches GitHub repository metadata/README indexing only. Never downloads rule
files, edits data/sources.json, or publishes subscription URLs.
"""
import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "data" / "sources.json"
OUTPUT = ROOT / "status" / "candidates.json"
API = "https://api.github.com/search/repositories"
SEARCH_QUERIES = [
    "topic:gkd-subscription",
    "topic:gkd-rules",
    "topic:gkd",
    "GKD subscription in:readme",
    "GKD 订阅 in:readme",
    "GKD coupon",
    "GKD 规则 in:readme",
    "GKD rules in:readme",
    "gkd-subscription in:name",
    "gkd_subscription in:name",
    "gkd-rules in:name",
    "GKD 第三方订阅 in:readme",
    "gkd.json5 in:readme",
    "gkd://import in:readme",
    "GKD 广告 跳过 in:readme",
    "GKD 开屏 in:readme",
    "GKD 弹窗 in:readme",
    "GKD 签到 in:readme",
    "GKD 领券 in:readme",
    "GKD subscription in:description",
    "GKD 订阅 in:description",
    "GKD 规则 in:description",
    "gkd rules in:description",
    f"GKD 订阅 in:readme pushed:>={datetime.now(timezone.utc).year}-01-01",
]

HIDDEN_BY_AUTHOR_POLICY = {
    # These authors prohibit public promotion or even public display; never list them.
    "shichunlai/gkd-rules",
    "aoguai/subscription",
    # Authors explicitly prohibit dissemination on domestic platforms; keep out of public indexes.
    "cjy0812/ling033_gkd_rules",
    "yanmuq/muqi_gkd",
    "lin-arm/gkd_subscription",
    "antiwall/gkd-subs",
    "aisouler/gkd_subscription",
    "lin-arm/gkd-rules",
    "aliuscode/gkd-subscription",
    "yachengmu/gkd_subscription_min",
    # This author explicitly prohibits any form of public display or dissemination.
    "mrlctate/gkd-mrlc",
    # This author explicitly requests no promotion beyond search-engine indexing.
    "emptylight370/gkd-subscription",
    # These authors explicitly describe their repositories as personal-use only / not for external distribution.
    "youshu2008/gkd-subscription",
    "wait1258/gkd-rules",
    # 2027-01-02 review: README explicitly prohibits dissemination or limits use to personal learning.
    "boonlove/gkd_subscription",
    "bennettchina/gkd-subscription",
    "jklw4/gkd-subscription",
    "michael0668/gkd-subscription",
    "moralts/gkd_subscription",
    "ligengk/gkd",
    "yangkeith/gkd_subscription",
    "lizhaohai369/fork-gkd-mrlc-ts",
    "ezn24/gkd_subscription_alsouler",
    "q595002599/aisouler_gkd_subscription",
    "362115815/gkd_subscription",
    "ky2421/hongguo-gkd",
    "redananas/gkd_custom_rules",
    "xiuwenzhuxu/gkd-miuix",
    "wong0728/bilibili-pause-ad-gkd",
    "iz123456/hongguo-manhua-ad-skip",
}

POLICY_EXCLUSIONS = {
    "mrlctate/gkd-mrlc", "xiake910/gdk-rules",
    "nisconder/nisconder-gkd-subscription", "dlbzm/gkd-merged-subscription",
    "aliuscode/gkd-subscription",
    "dear-ded/gkd-subscription", "hwind2021/gkd_subscription",
    "changeyao2/gkd-subscription", "ltt2077/gkd-merged",
    "nikulausrui/gkd_subscription", "yuangr/gkd-subscription",
    "hkx521/gkd-custom-subscription", "endlesswxk/gkd-ad-clean",
    "ll8194/gkd-rules", "reev3sx/gkd-personal-subscription",
    "yf9571341941-cmd/my-gkd-subscription", "gmyboy/gkdmy",
    "emptylight370/gkd-subscription", "alone-show/gkd-douyin-playlet-ad-skip",
    "sun-7706/gkd-merged-subscription", "gekkxxlloxo/gkd-subscription-aggregator",
    "yxgooo/sample-app",
    "san333-san/gkd-mirror", "angussleeping/gkd-subscription-watch",
    "hopol/gkd-sub-mirror", "a39908646/gkd-subscription",
    "zkj124578963/gkd_subscription_zkj",
    "yandongxu0821/gkd_subscription_rules",
    # Aggregators that ingest sources with explicit redistribution restrictions
    # or whose source set includes restricted upstream rules without clear permission.
    "2186748980/gkd-merged", "mmvsboy/gkd-merged",
    "briamafo/gkd-merge", "assassin002/gkd-sub", "deguuuu/gkd_subscription",
    # Aggregator explicitly combines unlicensed / restricted upstream rule sets.
    "oklazeno/gkd-subscription", "adpro-team/gkd_subscription",
    # These public repository entries are visible, but licensing / upstream rights remain unverified.
    "volcanosahrimp/gkd-rule", "ckylinmc/gkd-rule-extras", "lenoreric/gk-lemon-d",
    # 2027-01-02 review: personal-use-only entries, aggregators, or derivatives of restricted upstreams.
    "aisouler/gkd-subscription",
    "4fuu/gkd-subscription",
    "yesr00/gkd-subscription",
    "gooooddayy/l1-gkd-subscription",
    "xm0710/my-gkd-subscription",
    "xlreev3s/gkd_rules_aggregator",
    "luyongluying/gkd-rules",
    "chen-pi-2007/gkd-fanqie-fix",
    "jiangshang0725/gkd-reviewed-rules",
    "xsnowfox/gkd-subscription",
    "jack3344wong/jack_gkd_rules",
    "houliabc/gkd-focus-rules",
    "yllgod/gkd-subscription",
    "pai1233/gkd-subscription",
    "jessesenior/gkd-subscription",
    "wyitalia/gkd-sub",
    "ael-v/gkd-subscription",
    "wtbd666/gkd_subscription",
    "shishaojie1003/gkd_subscription",
    # 2027-01-02 review: private mirror / help repo and merged aggregators of restricted upstreams.
    "whaha4/gkd_control",
    "cjy0812/gkd_rules_help",
    "anan1425/gkd-merged-subscription",
    "fancy20221126/gkd-merged-rules",
    "fsy953643268/gkd-merged-subscription",
    "yun-369/gkd_ths_merged",
    "zlk1216/gkd-subscription",
    "kimhonwong/ltt2gkd_rules",
    "zwjst/gkd-rule-fusion",
}
TEMPLATE_FORKS = {
    "breathe0503/gkd_subscription", "wongchao-ig/subscription",
    "ningsixuan/my-gkd-sub", "625045508/gkd-",
    "panglw/gkd", "devlmeikrai/gkd-subscription",
    "664873568/gkd-subscription", "fugui0903/gkd-subscription",
    "ccav14/gkd_subscription", "gaofeng/gkd_subscription",
    "kunfu-578/gkd-subscription", "minipuffer/gkd_subscription",
    "xedmondy/gkd",
    "qing-xiao/subscription-template", "acgzoom/subscription-template",
    "hikarierniko/gkd_kit", "cooly0531-beep/gkdkukude", "afret0/gkd",
    "kon-318/gkd1", "08lbg8002-art/gkd", "lynukinox/gkduse",
    "kira-kasum/aaa", "liangism/gkd", "shixv/subscription-template",
    "linjoeel/8417", "sinchan3001/gkd", "fifizy/gkd",
    "0123z/gkd-subscription", "ywt1539/gkd-subscription",
    "song-xuan-xuan/gkd-sub",
    # 2027-01-02 review: README still matches the official subscription-template instructions.
    "rensss/gkd_subscription", "fengzhongsen/gkd-subscription",
    "laynelc/gkd-subscription", "soberis/gkd_subscription",
    "aitoyume/aaa-gkd-", "xuexuguang/gkd",
    "aumaraalee/gkd-subscription", "bytechaocai/gkd-subscription",
    "alayamanas/gkd-rules", "liurikyu/gdk",
    "mary-artifisial/gkd-rule", "praise579/gkd-subscription",
    "l1566/gkd_subscription", "llq098317-sketch/mygkd-rule",
    "jiuqianyuan/gkd_subscription",
}
LOW_SIGNAL_EXCLUSIONS = {
    "fatherest/joker", "malhotravansh26/erl-hub",
    "ninoh-fox/pixel2-rogue-os", "ninoh-fox/gme",
    "mahsa91/gkd-miccai2021", "chrisliu298/awesome-on-policy-distillation",
    # 2027-01-02 review: official GKD projects, unrelated projects, stale copies and mirrors.
    "gkd-kit/gkd", "gkd-kit/subscription", "gkd-kit/inspect", "gkd-kit/docs",
    "gkd-kit/subscription-template",
    "tarikbc/zyperos", "alvis-haoh/gkd", "thautwarm/gkd", "thautwarm/gkdhighlight",
    "thautwarm/gkdtex", "thautwarm/gkdbnf", "lancopku/gkd", "snw2021/gkd",
    "shawnli/on-policy-distillation", "ericreinsmidt/diatom", "sblg-claw/gkd-app",
    "lilyco-42/honor-x40-rmo-an00-kernelsu-guide",
    "wokula99/gkd-kit-subscription", "wokula99/gkd_subscription",
    "dashuaibi45678/gkd_subscription-adpro", "jamisonleo/gkd-subscription",
    "xiaowonet/local-subscription", "meverikc/gkd-backup",
    "matchallcode/vivo-x200-pro-root-notes", "qscj6/honor-gkd-shizuku",
}
TOOL_PROJECTS = {
    "topaltman/gkd-subscription", "lhj3432/ggkd", "10268697/gkd-xap",
    "zhaodebing/shunqi", "zhaodebing/lingxi-jump", "jjjj31/gkd-rule-studio",
    "wapython/gkd_rule_private", "farley-chen/gkd-rule-companion",
    "cjy0812/gkd-subscription-hub", "xiaobaiba999/skip-ad",
    "hopol/gkd-mirror", "finchcode-sudo/gkd",
    "84593320z/gkd-xa", "bingguang1/gkd-tetiao",
    "kunkai2002/splash-clean", "yzxr123/qunideguanggao",
    "ricklisfdsdf/phone-ad-cleanup", "adproqwq/mikumagicwand", "cuppur/bypass-ads", "wskeei/swipegap",
    # 2027-01-02 review: apps, generators, editors, monitors and aggregation pipelines.
    "17hwliao/zadix", "icetea916/icetea-gkd", "carlchanging/wuad",
    "nilvox/gkd-studio", "akivian/autogkd", "lizhuoyan17/autogkd",
    "birdnofoots/swd", "li395211/autoskip", "lay-zhu-02/cyan-skip",
    "sebastiannogo565-dev/qingping", "sktyou/dsh-phone-agent",
    "bitjuice80-bot/skipboy", "hugehardjiang/autocliker", "zoharzhao/tuoyu-clean",
    "yf9571341941-cmd/gkd-snapshot-manager", "mtongle/gkd-rule-builder",
    "iforgiveu/gkd-rule-generator", "baigegege/gkd-rule-writer",
    "hpliu01/gkd-subscription-authoring", "tiane-ira/gkd-editer",
    "tianfangyetan1/vscode-gkd-toolkit", "hy25888/jdd", "ajun0719/ajungkd-release",
    "xingyu55555/my-gkd-feed-test", "xingyu55555/gkd-personal-feed",
    "luoyoooo/my-gkd-hub", "sg-scale/gkd--v1.11.6", "sg-scale/gkd--v1.9.3",
    "gkd-rm-lab/gkd_control", "gkd-rm-lab/gkd_monitor", "adpro-team/ltt2gkd",
    "xingyu55555/my-gkd-feed", "fushengzhenjun/ad-filter-manager",
    "haaharden/toolbox-plugin-gkd", "pdchelloworld/qingtiao",
    "imohuan/gkd-skill", "scalable-group-key-distribution/gkd_source",
    "exflonx/gkd-subscription-finder", "janmk1453/gkd-rulegenerator",
    "teressalodas/gkd-snapshot2rule", "by-qyc/gkd-rule-workshop",
    "yechoo0321/gkd-auto", "ccxxfun/gkd-xa-hb-old",
}
MANUAL_REPOSITORY_SEEDS = {
    "xchhhh22222/qingping-gkd-rules", "trrrrw/gkd_subscription",
    "ghosttsm/gkd-rules", "winter-icecoke/gkd-subscription",
    "wjz983/gkd-subscription", "yuukias/gkd_rules",
    "acg-q/gkd-rules", "fengxuewu-gif/gkd-rules",
    "adproqwq/MikuMagicWand", "cuppur/bypass-ads", "ys8952/gkd-subscription",
    "VolcanoSAhrimp/gkd-rule", "CKylinMC/gkd-rule-extras",
    "LenorEric/GK-Lemon-D", "timyang2005/gkd-merged-subscription",
    "nullptr-leo/gkd-rules",
    "Zeknes/gkd-rules", "ry4nyu/gkd-rule", "tianyuez/gkd-rules",
    "xjohjrdy/gkd-rule", "wq880824/gkd-hongguo-subscription",
    "baidu0013/hongguo-short-drama-gkd",
    "yf9571341941-cmd/Personal-GKD-only-YF",
    "luyongluying/gkd-rules", "4fuu/gkd-subscription",
    "xsnowfox/GKD-Subscription",
}
MANUAL_RELEVANCE = {
    "clear3939/gkd_subscription_for_quzhi_campus_wechat_mini_program": "unclear",
    "youhunmo/gkd-wechat-hongbao": "unclear",
    "iluvboi/gkd_subscription": "unclear",
    "lancy69/gkd-subscription": "unclear",
    "tgmzo/gkd-one-link": "unclear",
    "briamafo/gkd-merge": "unclear",
    "assassin002/gkd-sub": "unclear",
    "marsgao/gkandroidlabgkdcoupon": "likely_subscription",
    "daze0515/my-gkd-rules": "likely_subscription",
    "xchhhh22222/qingping-gkd-rules": "unclear",
    "trrrrw/gkd_subscription": "unclear",
    "ghosttsm/gkd-rules": "unclear",
    "winter-icecoke/gkd-subscription": "unclear",
    "wjz983/gkd-subscription": "unclear",
    "yuukias/gkd_rules": "unclear",
    "acg-q/gkd-rules": "unclear",
    "fengxuewu-gif/gkd-rules": "unclear",
    "175cc/my-gkd-rules": "unclear",
    "zxmjq/gkd-rules": "unclear",
    "song-xuan-xuan/gkd-sub": "tool_or_template",
    "zeknes/gkd-rules": "likely_subscription",
    "ry4nyu/gkd-rule": "likely_subscription",
    "tianyuez/gkd-rules": "likely_subscription",
    "xjohjrdy/gkd-rule": "likely_subscription",
    "wq880824/gkd-hongguo-subscription": "likely_subscription",
    "baidu0013/hongguo-short-drama-gkd": "unclear",
    "yf9571341941-cmd/personal-gkd-only-yf": "likely_subscription",
}
MANUAL_REVIEW_STATUS = {
    "hancard/sportscampus-gkd-rules": "pending_metadata",
    "tgmzo/gkd-one-link": "pending_authorization",
    "youhunmo/gkd-wechat-hongbao": "no_remote_entry",
    "iluvboi/gkd_subscription": "pending_entry_authorization",
    "lancy69/gkd-subscription": "id_conflict",
    "ys8952/gkd-subscription": "pending_author_confirmation",
    "clear3939/gkd_subscription_for_quzhi_campus_wechat_mini_program": "no_remote_entry",
    "hastur0451/gkdself": "pending_license_id",
    "kkyoung2025/kkyoung": "template_fork",
    "daze0515/my-gkd-rules": "pending_metadata",
    "xchhhh22222/qingping-gkd-rules": "archived_gkd_backup",
    "trrrrw/gkd_subscription": "pending_license_id",
    "ghosttsm/gkd-rules": "pending_license",
    "winter-icecoke/gkd-subscription": "pending_license",
    "wjz983/gkd-subscription": "pending_license",
    "yuukias/gkd_rules": "pending_license_id",
    "acg-q/gkd-rules": "pending_license_id",
    "175cc/my-gkd-rules": "no_remote_entry",
    "zxmjq/gkd-rules": "no_remote_entry",
    "84593320z/gkd-xa": "not_subscription",
    "bingguang1/gkd-tetiao": "not_subscription",
    "kunkai2002/splash-clean": "not_subscription",
    "yzxr123/qunideguanggao": "not_subscription",
    "ricklisfdsdf/phone-ad-cleanup": "not_subscription",
    # 2027-01-02 review
    "wq880824/gkd-hongguo-subscription": "no_remote_entry",
    "baidu0013/hongguo-short-drama-gkd": "not_subscription",
    "xjohjrdy/gkd-rule": "id_conflict",
    "ry4nyu/gkd-rule": "id_conflict",
    "nervous0910/gkd-subscription": "no_remote_entry",
    "lancez/gkd-rules-subscription": "no_remote_entry",
    "qq610368720/gkd-subscription": "no_remote_entry",
    "yudong22/gkd-rules": "no_remote_entry",
    "caigao-pixel/gkd-sub": "no_remote_entry",
    "sayloveyi/gkd-subscription": "no_remote_entry",
    "daniel1929/gkd-subscription1": "no_remote_entry",
    "andy-wzy/gkd_dy": "no_remote_entry",
    "deng350/gkd-rules": "no_remote_entry",
    "tellyang/gkd_sub": "no_remote_entry",
    "baggioyfan/gkd-sub": "no_remote_entry",
    "qweseadog/gkd-sub": "no_remote_entry",
    "connercai/gkd-rules": "no_remote_entry",
    "wjie62121-cmyk/gkd-rules": "no_remote_entry",
    "summering1122/gkd-subscription": "no_remote_entry",
    "zhouquanemail/gkd-custom": "no_remote_entry",
    "arsenalxj/gkd-rules": "no_remote_entry",
    "wei8819566/my-gkd-rules": "no_remote_entry",
    "lorzl-c01/gkd-rule": "no_remote_entry",
    "lekaj24/gkd-ysp-global": "no_remote_entry",
    "mrijc/gkd-universal-adrules": "no_remote_entry",
    "sun-7706/gkd-openscreen-rules": "no_remote_entry",
    "jsllb1986/gkd-rules": "no_remote_entry",
}
MANUAL_REVIEW_NOTES = {
    "kkyoung2025/kkyoung": "仓库仍使用 GKD 官方模板 README，未找到作者明确给出的订阅导入说明或许可证；虽有自定义构建产物，仍需作者说明后再考虑收录。",
    "volcanosahrimp/gkd-rule": "README 仅提供 dist/gkd.json5 订阅地址，仓库未声明许可证；目前未发现明确的禁止公开展示声明。仅保留仓库入口，不提供订阅直链，待作者补充许可证与规则来源说明。",
    "ckylinmc/gkd-rule-extras": "README 定位为作者自用补充规则，未声明许可证；仅保留仓库入口，不提供订阅直链，不将其标记为推荐。",
    "lenoreric/gk-lemon-d": "README 仅提供订阅文件入口，未说明规则覆盖范围、许可证或上游来源；仅保留仓库入口，不提供订阅直链，待补充核验。",
    "hancard/sportscampus-gkd-rules": "README 提供公开 Raw 订阅地址，根目录 LICENSE 为 MIT；项目仅覆盖运动世界校园单一应用，README 未展示订阅 ID。README 另将 受限上游/GKD_subscription 作为主规则推荐来源，而该上游明确声明禁止在国内平台传播。当前未发现本项目规则直接复制该受限上游的证据，但其自身 MIT 许可不能授权传播上游订阅；正式收录前需补充 ID 证据，并确认本项目规则的独立来源与维护状态。",
    "tgmzo/gkd-one-link": "README 提供可导入的合并订阅及 ID 199427417，并声明 受限上游 部分依据作者授权；但授权记录是仓库维护者转述的会话声明，并非 受限上游 上游发布的标准许可证。需核实授权真实性、范围和是否允许公开聚合分发，确认前不进入正式目录。",
    "hastur0451/gkdself": "README 提供 Raw 与 jsDelivr 订阅入口，项目定位为小米 / HyperOS 自用规则；未见明确许可证、公开再分发声明或订阅 ID。保留待核验，不推定作者允许第三方目录收录。",
    "assassin002/gkd-sub": "README 明确为多上游合并并提供 CDN 产物；构建脚本拉取 受限上游(id667)、甘霖和其他受限上游，但未见 受限上游 授权依据或独立许可证声明。仅保留仓库索引，不提供导入直链；待补齐授权证据再评估。",
    "marsgao/gkandroidlabgkcoupon": "作者 README 提供远程订阅 URL，明示订阅 ID 82640113，LICENSE 为 CC BY-NC-SA 4.0。该项目是拼多多领券/签到专项规则，不是通用广告订阅；包含自动点击流程，作者要求脚本任务模式先关闭重叠 GKD 规则，并明确不自动下单或付款。仅作为专项候选，导入前需理解自动化行为与规则重叠风险。",
    "2186748980/gkd-merged": "README 与 docs/sources.md 明确聚合 受限上游、甘霖、受限上游、Adpro 等上游；未见 受限上游 公开再分发授权依据。仅保留仓库索引，不提供聚合产物直链，也不作为推荐订阅源。",
    "mmvsboy/gkd-merged": "README 明确聚合 受限上游、其他受限上游、甘霖、其他受限上游等来源；未见 受限上游 公开再分发授权依据。仅保留仓库索引，不提供聚合产物直链，也不作为推荐订阅源。",
    "xiaobaiba999/skip-ad": "这是 GKD 内核融合的 Android 广告跳过应用，README 说明内置社区 id667 订阅；不是独立订阅源，不纳入订阅候选。",
    "hopol/gkd-mirror": "这是 gkd-kit/gkd 客户端源码与 APK 镜像仓库，不是独立第三方订阅源。",
    "finchcode-sudo/gkd": "这是 GKD-Plus 客户端增强分支，提供 AI 规则生成等应用功能，不是独立订阅源。",
    "yxgooo/sample-app": "README 明确称规则内容来自 受限上游 id667，并进行结构修复和再分发；未见上游作者公开授权依据。仅保留项目仓库线索供用户核对，不提供衍生规则直链。",
    "hikarierniko/gkd_kit": "README 与官方 subscription-template 模板说明一致，未提供作者自己的订阅入口。",
    "cooly0531-beep/gkdkukude": "README 与官方 subscription-template 模板说明一致，未提供作者自己的订阅入口。",
    "afret0/gkd": "README 与官方 subscription-template 模板说明一致，未提供作者自己的订阅入口。",
    "kon-318/gkd1": "README 与官方 subscription-template 模板说明一致，未提供作者自己的订阅入口。",
    "08lbg8002-art/gkd": "README 与官方 subscription-template 模板说明一致，未提供作者自己的订阅入口。",
    "lynukinox/gkduse": "README 与官方 subscription-template 模板说明一致，未提供作者自己的订阅入口。",
    "kira-kasum/aaa": "README 与官方 subscription-template 模板说明一致，未提供作者自己的订阅入口。",
    "liangism/gkd": "README 与官方 subscription-template 模板说明一致，未提供作者自己的订阅入口。",
    "shixv/subscription-template": "README 与官方 subscription-template 模板说明一致，未提供作者自己的订阅入口。",
    "linjoeel/8417": "README 与官方 subscription-template 模板说明一致，未提供作者自己的订阅入口。",
    "sinchan3001/gkd": "README 与官方 subscription-template 模板说明一致，未提供作者自己的订阅入口。",
    "fifizy/gkd": "README 与官方 subscription-template 模板说明一致，未提供作者自己的订阅入口。",
    "fatherest/joker": "默认分支未找到 README，无法确认项目用途、订阅入口或授权；暂不视为可导入来源。",
    "briamafo/gkd-merge": "项目定位为本地 / Actions 多源订阅合并工具，不是独立规则维护者；同时配置含授权边界待核验的上游来源。",
    "clear3939/gkd_subscription_for_quzhi_campus_wechat_mini_program": "README 仅说明针对趣智校园小程序的单一规则，未提供远程订阅导入 URL；虽然仓库元数据标注 MIT，仍需作者提供正式订阅入口及 ID 后再考虑收录。",
    "youhunmo/gkd-wechat-hongbao": "README 定位为微信红包自动领取的本地规则，但未提供可直接导入的远程订阅 URL；不作为正式远程订阅源。",
    "iluvboi/gkd_subscription": "README 定位为跟踪 受限上游 上游并维护独立订阅，但未提供清晰的公开导入 URL，且未声明许可证；需作者明确订阅入口、授权范围及上游规则来源。",
    "daze0515/my-gkd-rules": "README 提供标准 GKD 订阅入口 subscription.json，根目录 LICENSE 为 MIT，并说明使用官方选择器解析器进行 CI 校验；README 未公开订阅元数据 ID。按本项目审查边界不下载或解析规则文件补查 ID，因此需作者在 README 或独立元数据中补充 ID 后再评估正式收录。",
    "xchhhh22222/qingping-gkd-rules": "README 明示旧 GKD 订阅 ID 20261023、Raw / jsDelivr 入口，并说明旧规则来自 ganlinte/GKD-subscription 的 MIT 许可版本，仓库保留 THIRD_PARTY_LICENSE.txt；但 README 已明确当前主力转为李跳跳，GKD 规则仅作旧版备份且停止维护。降为待确认并标记为历史 GKD 备份，不作为活跃订阅候选。",
    "trrrrw/gkd_subscription": "README 提供 Raw / jsDelivr 订阅入口，项目为个人订阅构建流程；未见明确许可证或 README 中的订阅 ID。公开入口不等于授权目录转载或再分发，暂待补证。",
    "ghosttsm/gkd-rules": "README 提供公开订阅入口并声明订阅 ID 860412，但未找到明确许可证；暂时只确认作者公开提供 GKD 导入入口，不推定允许转载或再分发。",
    "winter-icecoke/gkd-subscription": "README 提供公开 Raw / jsDelivr 入口并声明订阅 ID 123321256，但定位为自用规则且未见明确许可证；需确认作者是否允许公开目录收录及当前维护状态。",
    "wjz983/gkd-subscription": "README 提供 Gitee 主源和 GitHub 备份导入入口，但未见明确许可证或订阅元数据 ID；需补充授权与元数据证据。",
    "yuukias/gkd_rules": "README 提供 JD / 美团专项订阅 JSON 入口，但未见明确许可证或订阅 ID；需确认订阅元数据、维护状态和公开收录边界。",
    "acg-q/gkd-rules": "README 提供 Raw 订阅入口，但仓库最后推送时间较早，且未见明确许可证或订阅 ID；暂列低优先级待核验。",
    "fengxuewu-gif/gkd-rules": "README 提供个人自动打卡订阅 Raw 地址，但未见明确许可证或订阅 ID；专项自动化规则需进一步核实作者授权与维护状态。",
    "175cc/my-gkd-rules": "README 将项目定位为 id667 的个人补充订阅，但没有提供 GKD 可直接导入的远程 URL，也未见许可证；暂不提供导入入口。",
    "84593320z/gkd-xa": "这是 GKD-XA Android 客户端分支，不是独立订阅源；README 说明可兼容社区订阅。",
    "bingguang1/gkd-tetiao": "这是 GKD 的非官方 Android 客户端分支，内置规则和防护功能，不是独立远程订阅源。",
    "kunkai2002/splash-clean": "这是集成 GKD 规则与 OCR 的 Android 广告跳过应用，不是独立订阅源。",
    "yzxr123/qunideguanggao": "这是本地广告识别与自动跳过 Android 应用，使用打包的第三方规则子集，不是独立订阅源。",
    "ricklisfdsdf/phone-ad-cleanup": "这是通过 ADB 清理 Android 广告的 Claude Code 插件，可配置 GKD 订阅，但不是独立订阅源。",
    "zxmjq/gkd-rules": "仓库刚创建，README 只有项目名，没有可确认的规则说明、远程订阅入口、订阅 ID 或许可证；保留观察，不作为可导入订阅候选。",
    "deguuuu/gkd_subscription": "作者 README 明确声明禁止在中国境内平台传播；本导航仅保留仓库索引供用户查看作者原始说明，不提供订阅直链，也不将其标记为推荐。",
    "adpro-team/gkd_subscription": "README 明确项目后续主要同步 受限上游 规则并混合个人规则；受限上游 上游未声明许可证，仓库自身 SATA 2.0 声明不能替代上游授权。仅保留仓库线索，不提供整合订阅直链。",
    "oklazeno/gkd-subscription": "README 明确该项目是多源整合版，列明合并 受限上游、其他受限上游、甘霖、其他受限上游规则；其中 受限上游 与其他受限上游未声明允许再分发，且 受限上游 README 明确禁止在国内平台传播。仓库自身 GitHub license 为 NOASSERTION，未找到独立许可证文件。其公开订阅地址不构成上游授权；正式目录保留待复核条目，不提供导入入口。",
    "song-xuan-xuan/gkd-sub": "GitHub 元数据标记为 gkd-kit/subscription-template 的模板派生仓库；README 仍是官方模板使用说明，要求用户自行创建订阅并修改 ID，没有作者维护的规则说明或实际订阅源。归类为模板，不作为订阅候选。",
    "adproqwq/mikumagicwand": "这是用于 GKD 网页审查工具的用户脚本，提供开发辅助功能，并非 GKD 远程订阅源。",
    "cuppur/bypass-ads": "这是基于 GKD 的 Android 广告跳过应用。README 明确公开 APK 不含完整第三方规则包，完整规则需用户自行准备；不是独立远程订阅源。",
    "wskeei/swipegap": "这是 GPL-3.0 Android 专注与应用拦截工具，不是 GKD 远程订阅源。",
    "hwind2021/gkd_subscription": "README 明确整合 Lin-arm/GKD_subscription 与 Lin-arm/gkd-Rules，并声明禁止在国内平台传播原始规则文件；未提供上游授权覆盖整合分发的独立证据。只保留仓库审核线索，不展示订阅直链。",
    "dlbzm/gkd-merged-subscription": "README 声明下载、合并十份第三方订阅，生成时间为 2026-10-23；多上游许可和再分发授权未逐项核实，且维护状态需复核。只保留仓库审核线索，不展示订阅直链。",
    "youshu2008/gkd-subscription": "作者 README 明确标注个人自用且不对外分发；依据作者声明从公开候选页移除，不展示仓库入口或订阅链接。",
    "wait1258/gkd-rules": "作者 README 明确标注个人自用备份、请勿公开传播，且基于声明禁止国内平台传播的上游规则裁剪；依据作者声明从公开候选页移除。",
    "dear-ded/gkd-subscription": "README 声明每日整合多个上游订阅，其中部分上游具有传播限制；逐项授权和整合再分发许可未核实。只保留仓库审核线索，不提供订阅直链。",
    "timyang2005/gkd-merged-subscription": "README 声明合并多个上游订阅，但未提供逐项来源授权或整合许可；最近推送时间较早。只保留仓库审核线索，不提供订阅直链。",
    "nullptr-leo/gkd-rules": "README 仅给出订阅文件入口，缺少用途、来源链、订阅 ID 和许可证说明；只保留仓库审核线索，不提供订阅直链。",
    # 2027-01-02 review round
    "zeknes/gkd-rules": "README 提供公开 Raw 订阅入口与订阅 ID 1832067419，但规则含美团退款申请流程（资金相关主动操作），作者自述尚未真机验证；保留待核验，不提供导入直链。",
    "ry4nyu/gkd-rule": "README 提供 Raw / jsDelivr 订阅入口，但订阅 ID 仍为模板默认值 233，存在与其他订阅冲突的风险；保留待核验，不提供导入直链。",
    "xjohjrdy/gkd-rule": "README 仅提供 jsDelivr 地址，订阅 ID 为模板默认值 233、名称为 Subscription，存在 ID 冲突风险；保留待核验，不提供导入直链。",
    "tianyuez/gkd-rules": "该仓库是 BrainGuard 应用的规则源（App 内置订阅地址，订阅文件 id=2026121101、version=23），README 主要面向 BrainGuard 而非公开 GKD 订阅；暂作为待核验线索，不进入正式目录。",
    "yf9571341941-cmd/personal-gkd-only-yf": "README 提供公开订阅地址与 ID 957135，但订阅文件以完整规则基线合并，未披露基线来源与许可证；来源链不清晰，保留待核验，不提供导入直链。",
    "wq880824/gkd-hongguo-subscription": "仓库将 baidu0013/hongguo-short-drama-gkd 的红果短剧规则封装为订阅文件（id=20261220、version=19），但 README 未提供任何导入地址；缺少作者公开入口说明，暂不收录。",
    "baidu0013/hongguo-short-drama-gkd": "仓库 gkd.json5 为单应用规则片段（顶层为 id/name/groups，没有 apps/version），并非完整 GKD 订阅文件；README 称其为完整订阅与文件结构不符，不能作为远程订阅导入。",
    "nervous0910/gkd-subscription": "仓库仅有 dist 目录、没有 README，未提供公开导入入口说明；无法确认订阅用途、授权与维护方式，暂不收录。",
    "4fuu/gkd-subscription": "README 明确为多源合并订阅（含受限传播上游 Lin-arm、aoguai 等），逐项再分发授权未核实；只保留审核线索，不提供导入直链。",
    "xsnowfox/gkd-subscription": "README 明确合并 Ganlin 与 Meng 等上游并发布自有订阅；上游规则再分发许可未逐项核实，只保留审核线索，不提供导入直链。",
    "luyongluying/gkd-rules": "README 明确以 oklazeno/gkd-subscription（本站待核验、上游授权不清）为主体合并 Alone-show 抖音规则；继承授权不确定问题，只保留审核线索，不提供导入直链。",
}


PUBLIC_UPSTREAM_REDACTIONS = (
    (r"(?i)lin-arm", "受限上游"),
    (r"(?i)aisouler", "其他受限上游"),
    (r"(?i)mengnianxiaoyao|梦念逍遥", "其他受限上游"),
    (r"(?i)aoguai|奥怪", "其他受限上游"),
    (r"(?i)mrlctate|mrlc", "其他受限上游"),
    (r"(?i)ganlinte|甘霖", "其他上游"),
    (r"言木七", "其他上游"),
)


def sanitize_public_text(value):
    """Remove restricted upstream names from a public descriptive text."""
    if not isinstance(value, str):
        return value
    for pattern, replacement in PUBLIC_UPSTREAM_REDACTIONS:
        value = re.sub(pattern, replacement, value)
    return value


def sanitize_public_candidate(candidate):
    """Remove restricted upstream names from public descriptive fields."""
    text_fields = (
        "description", "relevance_note", "review_note", "audit_reason",
        "audit_label", "notes", "summary",
    )
    for field in text_fields:
        if field in candidate:
            candidate[field] = sanitize_public_text(candidate[field])
    return candidate


def search(query, headers):
    params = urlencode({"q": query, "sort": "updated", "order": "desc", "per_page": 100})
    request = Request(f"{API}?{params}", headers=headers)
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def classify(repo):
    full_name = (repo.get("full_name") or "").lower()
    description = repo.get("description") or ""
    topics = repo.get("topics") or []
    name_desc = (repo.get("name") or "") + " " + description
    haystack = (name_desc + " " + " ".join(topics)).lower()
    nd = name_desc.lower()
    has_gkd = "gkd" in nd or "gkd" in topics or "gkd-rules" in topics
    has_subscription = any(t in nd for t in ("订阅", "规则", "subscription", "rule"))

    if full_name in TEMPLATE_FORKS:
        relevance = "tool_or_template"
        note = "已人工抽查：README 仍为 GKD 官方 subscription-template 模板说明，未提供明确的作者订阅导入入口；暂不视为可用订阅源。"
    elif full_name in TOOL_PROJECTS:
        relevance = "tool_or_template"
        note = "已人工抽查：项目定位为 GKD 工具、规则生成器或自动化流水线，不是可直接导入的独立订阅源。"
    elif has_gkd and has_subscription:
        relevance = "likely_subscription"
        note = "仓库名称、描述或主题涉及 GKD 与订阅/规则；仍需人工核验 README、真实导入入口和授权。"
    elif has_gkd and any(t in haystack for t in ("工具", "tool", "template", "模板", "editor", "辅助", "lab")):
        relevance = "tool_or_template"
        note = "更像 GKD 工具、模板或辅助项目，不应直接当作可导入订阅。"
    else:
        relevance = "unclear"
        note = "仅凭仓库元数据无法确认是否为 GKD 可导入订阅；可能是误标 Topic 或无关项目。"
    return relevance, note


def apply_audit_metadata(candidates, previous_doc):
    """Preserve manual review decisions across automated discovery refreshes."""
    previous = {
        str(item.get("full_name", "")).lower(): item
        for item in previous_doc.get("candidates", [])
        if isinstance(item, dict) and item.get("full_name")
    }
    audit_fields = (
        "audit_checked_at", "audit_decision", "audit_label",
        "audit_reason", "promotion_eligible",
    )
    today = datetime.now(timezone.utc).date().isoformat()
    for candidate in candidates:
        old = previous.get(str(candidate.get("full_name", "")).lower())
        if old:
            for field in audit_fields:
                if field in old:
                    candidate[field] = old[field]
            if candidate.get("review_status") in {"not_subscription", "template_fork", "no_remote_entry"}:
                candidate.update({
                    "audit_decision": "exclude",
                    "audit_label": "不符合独立订阅源收录条件",
                    "audit_reason": candidate.get("review_note") or candidate.get("relevance_note") or "项目不是可独立导入的 GKD 订阅源。",
                    "promotion_eligible": False,
                })
            elif candidate.get("review_status") == "policy_limited" and "自动发现候选" in str(old.get("audit_reason", "")):
                candidate.update({
                    "audit_label": "多来源授权待核验",
                    "audit_reason": candidate.get("review_note") or candidate.get("relevance_note") or "多来源规则的授权与再分发边界尚未核实。",
                    "promotion_eligible": False,
                })
            continue

        status = candidate.get("review_status", "needs_review")
        if status in {"template_fork", "not_subscription", "no_remote_entry"}:
            decision, label = "exclude", "不符合独立订阅源收录条件"
        elif status in {"policy_limited", "archived_gkd_backup"}:
            decision, label = "restricted_hold", "传播 / 来源受限"
        else:
            decision, label = "hold_evidence", "证据不足"
        candidate.update({
            "audit_checked_at": today,
            "audit_decision": decision,
            "audit_label": label,
            "audit_reason": candidate.get("review_note") or candidate.get("relevance_note") or "新发现候选，等待人工核验。",
            "promotion_eligible": False,
        })
    return candidates


def build_audit_summary(candidates, previous_doc, hidden_by_author_policy=None, hidden_candidate_count=0):
    """Rebuild machine-checked counters while retaining cumulative manual notes."""
    old = previous_doc.get("audit", {}) if isinstance(previous_doc, dict) else {}
    if hidden_by_author_policy is None:
        hidden_by_author_policy = int(old.get("hidden_by_author_policy", 0) or 0)
    status_counts = {}
    for candidate in candidates:
        status = candidate.get("review_status", "needs_review")
        status_counts[status] = status_counts.get(status, 0) + 1
    return {
        "checked_at": datetime.now(timezone.utc).date().isoformat(),
        "total_reviewed": len(candidates),
        "policy": sanitize_public_text(old.get(
            "policy",
            "新发现候选默认进入待审；正式收录必须有作者公开导入入口和可核验来源信息。",
        )),
        "promotion_count": sum(1 for item in candidates if item.get("promotion_eligible") is True),
        "status_counts": status_counts,
        "detailed_readme_reviews": old.get("detailed_readme_reviews", 0),
        "reviewed_sources": old.get("reviewed_sources", ["候选仓库 README", "GitHub 仓库元数据"]),
        "note": sanitize_public_text(
            old.get("note", "自动发现不会自动转正；新增项目需要人工复核。")
        ),
        "total_examined": max(int(old.get("total_examined", 0) or 0), len(candidates) + int(old.get("promoted_count", 0) or 0) + hidden_by_author_policy),
        "promoted_count": int(old.get("promoted_count", 0) or 0),
        "hidden_by_author_policy": hidden_by_author_policy,
        "hidden_candidate_count": hidden_candidate_count,
    }



def main():
    known = {"https://github.com/yunyu614/gkd-subscription-hub"}
    for item in json.loads(SOURCES.read_text(encoding="utf-8")):
        if item.get("repository"):
            known.add(item["repository"].rstrip("/").lower())

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "GKD-Subscription-Hub-Discovery",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    merged = {}
    successful_queries = []
    search_errors = []
    for index, query in enumerate(SEARCH_QUERIES):
        try:
            payload = search(query, headers)
            successful_queries.append(query)
            for repo in payload.get("items", []):
                key = (repo.get("full_name") or "").lower()
                if not key:
                    continue
                if key not in merged:
                    merged[key] = repo
                    merged[key]["_discovery_sources"] = []
                merged[key]["_discovery_sources"].append(query)
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
            search_errors.append({"query": query, "error": str(exc)[:300]})
        if index < len(SEARCH_QUERIES) - 1:
            time.sleep(1)

    if not successful_queries:
        raise RuntimeError("All GitHub discovery searches failed: " + json.dumps(search_errors, ensure_ascii=False))

    # Curated seeds cover niche repositories that search ranking may omit.
    for full_name in sorted(MANUAL_REPOSITORY_SEEDS | POLICY_EXCLUSIONS | HIDDEN_BY_AUTHOR_POLICY):
        try:
            endpoint = API.rsplit("/search/repositories", 1)[0] + "/repos/" + full_name
            request = Request(endpoint, headers=headers)
            with urlopen(request, timeout=20) as response:
                repo = json.load(response)
            key = (repo.get("full_name") or full_name).lower()
            if key not in merged:
                merged[key] = repo
                merged[key]["_discovery_sources"] = []
            merged[key]["_discovery_sources"].append(
                "policy_review_seed" if full_name in POLICY_EXCLUSIONS else "manual_review_seed"
            )
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
            search_errors.append({"query": "manual_seed:" + full_name, "error": str(exc)[:300]})
        time.sleep(0.2)

    candidates = []
    excluded_count = 0
    policy_limited_count = 0
    archived_count = 0
    known_count = 0
    low_signal_count = 0
    for full_name, repo in merged.items():
        repo_key = (full_name or "").strip().lower()
        if repo_key in HIDDEN_BY_AUTHOR_POLICY:
            excluded_count += 1
            continue
        if repo_key.startswith("sls-org-testing-") or repo_key.endswith("/adpro-team-gkd_ths_list"):
            low_signal_count += 1
            continue
        url = (repo.get("html_url") or "").rstrip("/")
        if not url:
            continue
        if url.lower() in known:
            known_count += 1
            continue
        if repo.get("archived"):
            archived_count += 1
            continue
        policy_limited = repo_key in POLICY_EXCLUSIONS
        if policy_limited:
            # Keep discovery metadata visible for user navigation, but never expose
            # subscription endpoints or treat the repository as verified/recommended.
            policy_limited_count += 1
        if not policy_limited and repo_key in LOW_SIGNAL_EXCLUSIONS:
            low_signal_count += 1
            continue
        repo_identity = " ".join([repo.get("name") or "", repo.get("description") or "", " ".join(repo.get("topics") or [])]).lower()
        if "gkd" not in repo_identity and not policy_limited:
            low_signal_count += 1
            continue

        relevance, relevance_note = classify(repo)
        if repo_key in MANUAL_RELEVANCE:
            relevance = MANUAL_RELEVANCE[repo_key]
            relevance_note = "已人工核验 README：请结合下方人工备注确认订阅入口、授权、元数据和维护条件；候选不代表推荐。"
        review_note = "自动发现候选；需人工核对 README、实际订阅入口、许可证、作者传播限制及上游来源。"
        if repo_key == "lancy69/gkd-subscription":
            review_note += " 该仓库公开订阅文件 id=0，可能与 GKD 内置默认订阅冲突；待确认前不建议导入。"
        if repo_key in MANUAL_REVIEW_NOTES:
            review_note += " " + MANUAL_REVIEW_NOTES[repo_key]

        review_status = MANUAL_REVIEW_STATUS.get(repo_key, "needs_review")
        if repo_key in TOOL_PROJECTS:
            review_status = "not_subscription"
        elif repo_key in TEMPLATE_FORKS:
            review_status = "template_fork"
        if policy_limited:
            review_status = "policy_limited"
            relevance_note = "已触发传播或来源边界审查规则。这里只展示上游仓库线索，不提供订阅直链；具体限制以作者原始声明和来源链为准。"
            if repo_key not in MANUAL_REVIEW_NOTES:
                review_note += " 本项目因传播限制或上游来源授权边界不清而单独标记；请查看作者原始说明，不应将本站收录理解为授权或推荐。"

        candidates.append({
            "full_name": repo.get("full_name"),
            "repository": url,
            "description": repo.get("description") or "",
            "stars": repo.get("stargazers_count", 0),
            "forks": repo.get("forks_count", 0),
            "pushed_at": repo.get("pushed_at"),
            "updated_at": repo.get("updated_at"),
            "language": repo.get("language"),
            "topics": repo.get("topics") or [],
            "default_branch": repo.get("default_branch"),
            "discovery_sources": repo.get("_discovery_sources", []),
            "review_status": review_status,
            "relevance": relevance,
            "relevance_note": relevance_note,
            "review_note": review_note,
        })

    candidates.sort(key=lambda x: (x["pushed_at"] or "", x["stars"]), reverse=True)
    previous_doc = {}
    if OUTPUT.exists():
        try:
            previous_doc = json.loads(OUTPUT.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            previous_doc = {}
    candidates = apply_audit_metadata(candidates, previous_doc)
    hidden_candidates = [
        item for item in candidates
        if item.get("audit_decision") == "restricted_hold"
        or item.get("review_status") == "pending_author_confirmation"
    ]
    old_audit = previous_doc.get("audit", {})
    old_hidden = int(old_audit.get("hidden_by_author_policy", 0) or 0)
    old_hidden_candidates = int(old_audit.get("hidden_candidate_count", 0) or 0)
    hidden_base = max(0, old_hidden - old_hidden_candidates)
    hidden_by_author_policy = hidden_base + len(hidden_candidates)
    # Do not expose repositories with explicit author/publication restrictions or unresolved author permission.
    candidates = [
        item for item in candidates
        if item.get("audit_decision") != "restricted_hold"
        and item.get("review_status") != "pending_author_confirmation"
    ]
    candidates = [sanitize_public_candidate(item) for item in candidates]
    audit = build_audit_summary(candidates, previous_doc, hidden_by_author_policy, len(hidden_candidates))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps({
        "discovered_at": datetime.now(timezone.utc).isoformat(),
        "source": API,
        "search_queries": SEARCH_QUERIES,
        "successful_queries": successful_queries,
        "search_errors": search_errors,
        "total_candidates": len(candidates),
        "unique_repositories_found": len(merged),
        "excluded_known": known_count,
        "excluded_archived": archived_count,
        "excluded_low_signal": low_signal_count,
        "excluded_by_policy": excluded_count + len(hidden_candidates),
        "included_policy_limited": 0,
        "note": "候选清单不代表已审核或推荐。作者明确限制公开展示/传播、或尚未确认允许公开展示的项目会从公开候选中排除；受限来源不会提供订阅直链。",
        "audit": audit,
        "candidates": candidates,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Searches succeeded: {len(successful_queries)}/{len(SEARCH_QUERIES)}; "
          f"found {len(candidates)} review-only candidates.")


if __name__ == "__main__":
    main()
