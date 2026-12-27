# son.zhiaon.top 全站自动体检 & 修复索引

最近检查：2026-12-27 22:47　｜　每天 09:40（北京时间）自动重跑，无需人工操作

- 全站模块：**1868**　体检有 ERROR：**34**（自动修复 **9** · 需人工 **25**）
- **没出现在下面表格里的模块 = 体检通过**，直接安装站里的原链接即可。
- 出现过的模块若以后被作者修好，会自动从这里消失。

## 可直接安装的已修复模块（9）

| 模块 | 作者 | 修复内容 | 安装链接 |
|---|---|---|---|
| Hey News！ (`applenewsbilingual`) | Hey-sayiwanna | {{繁体中文}} -> {{{繁体中文}}}；{{翻译引擎}} -> {{{翻译引擎}}}；{{翻译出口策略}} -> {{{翻译出口策略}}}；{{译文样式}} -> {{{译文样式}}} | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/applenewsbilingual.fixed.sgmodule` |
| 毒奶特供(2026年12月01日更新) (`adblock4limbo`) | elnfnoosm | Loon url request-header/response-header -> Surge [Header Rewrite]（1 条） | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/adblock4limbo.fixed.sgmodule` |
| 🍟 Fries: 🌐 DNS enhanced (`dns-2`) | VirgilClyne | DoH Host 映射移除 IPv6 地址（dns.google, cloudflare-dns.com, 1dot1dot1dot1.cloudflare-dns.com, one.one.one.one, dns.alidns.com, dns.twnic.tw, ordns.he.net） | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/dns-2.fixed.sgmodule` |
| 🍟 Fries: 🌐 DNS enhanced β (`dns-beta`) | VirgilClyne | DoH Host 映射移除 IPv6 地址（dns.google, cloudflare-dns.com, 1dot1dot1dot1.cloudflare-dns.com, one.one.one.one, dns.alidns.com, dns.twnic.tw, ordns.he.net） | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/dns-beta.fixed.sgmodule` |
| [Sukka] Local DNS Mapping (`local-dns-mapping`) | BlackSpacee | DoH Host 映射移除 IPv6 地址（dns.alidns.com） | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/local-dns-mapping.fixed.sgmodule` |
| GeneralSettings (`generalsettings`) | gys619 | DoH Host 映射移除 IPv6 地址（dns.google, cloudflare-dns.com, 1dot1dot1dot1.cloudflare-dns.com, one.one.one.one, dns.alidns.com, dns.twnic.tw, ordns.he.net） | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/generalsettings.fixed.sgmodule` |
| VidHub替换user-agent (`vidhub-user-agent`) | anyehttp | {{{https://}}} -> {{{添加URL正则}}}（默认值匹配参数名）；{{{name}}} -> {{{添加hostname}}}（默认值匹配参数名） | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/vidhub-user-agent.fixed.sgmodule` |
| 网络接口信息 (`interface-info-ncompact`) | @xream https://t.me/zhetengsha | icon=wifi.router&icon-color=#6699FF -> icon={{{ICON}}}；STYLE=ncompact -> STYLE={{{STYLE}}} | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/interface-info-ncompact.fixed.sgmodule` |
| 网络接口信息 (`interface-info-normal`) | @xream https://t.me/zhetengsha | icon=wifi.router&icon-color=#6699FF -> icon={{{ICON}}}；STYLE=normal -> STYLE={{{STYLE}}} | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/interface-info-normal.fixed.sgmodule` |

## 自动修复搞不定、需人工（25）

| 模块 | 作者 | 未解决问题 | 文件 |
|---|---|---|---|
| 广告拦截&净化合集 (`blockads-2`) | 奶思 | 残留 Loon 风格单花括号 {purifyComment}（Surge 不替换）；残留 Loon 风格单花括号 {displayUpList}（Surge 不替换）；残留 Loon 风格单花括号 {PRGG}（Surge 不替换）；残留 Loon 风格单花括号 {PRRK}（Surge 不替换）；残留 Loon 风格单花括号 {PRDRD}（Surge 不替换）；残留 Loon 风格单花括号 {PRSCVPT}（Surge 不替换）；残留 Loon 风格单花括号 {PRST}（Surge 不替换）；残留 Loon 风格单花括号 {PRRR}（Surge 不替换）；残留 Loon 风格单花括号 | `fixed/auto/needs-manual/blockads-2.sgmodule` |
| 百度贴吧去广告 (`module-34`) | Kefat | 使用了未声明的占位符: {{{per_filter_video}}} | `fixed/auto/needs-manual/module-34.sgmodule` |
| 网易云音乐 (`neteasecloudmusic`) | 奶思 | 残留 Loon 风格单花括号 {PRGG}（Surge 不替换）；残留 Loon 风格单花括号 {PRRK}（Surge 不替换）；残留 Loon 风格单花括号 {PRDRD}（Surge 不替换）；残留 Loon 风格单花括号 {PRSCVPT}（Surge 不替换）；残留 Loon 风格单花括号 {PRST}（Surge 不替换）；残留 Loon 风格单花括号 {PRRR}（Surge 不替换）；残留 Loon 风格单花括号 {HMPR}（Surge 不替换）；残留 Loon 风格单花括号 {PRMST}（Surge 不替换）；残留 Loon 风格单花括号 {PRCN}（Surge 不替换 | `fixed/auto/needs-manual/neteasecloudmusic.sgmodule` |
| 哔哩哔哩 (`bilibili-4`) | 奶思 | 残留 Loon 风格单花括号 {purifyComment}（Surge 不替换）；残留 Loon 风格单花括号 {displayUpList}（Surge 不替换） | `fixed/auto/needs-manual/bilibili-4.sgmodule` |
| AD ByeBye+ 2.x (`all-in-one-2-x`) | @hututu0 & Everyone in the community | 使用了未声明的占位符: {{{displayUpList}}}, {{{logLevel}}}, {{{optimizeRequest}}}, {{{per_filter_video_thread}}}, {{{purifyComment}}}, {{{sponsorBlock}}} | `fixed/auto/needs-manual/all-in-one-2-x.sgmodule` |
| AppRemoveAds (`appremoveads`) | gys619 | 使用了未声明的占位符: {{{displayUpList}}}, {{{logLevel}}}, {{{purifyComment}}}, {{{sponsorBlock}}}；残留 Loon 风格单花括号 {purifyComment}（Surge 不替换）；残留 Loon 风格单花括号 {displayUpList}（Surge 不替换） | `fixed/auto/needs-manual/appremoveads.sgmodule` |
| 青海移动@${env} (`10086-tpl`) | gsons | 残留 Loon 风格单花括号 {baseUrl}（Surge 不替换）；残留 Loon 风格单花括号 {version}（Surge 不替换） | `fixed/auto/needs-manual/10086-tpl.sgmodule` |
| 腾讯大王卡动态免流@${env} (`tencent-tpl`) | gsons | 残留 Loon 风格单花括号 {baseUrl}（Surge 不替换）；残留 Loon 风格单花括号 {version}（Surge 不替换） | `fixed/auto/needs-manual/tencent-tpl.sgmodule` |
| 筋斗云@${env} (`cloud-tpl`) | gsons | 残留 Loon 风格单花括号 {baseUrl}（Surge 不替换）；残留 Loon 风格单花括号 {version}（Surge 不替换） | `fixed/auto/needs-manual/cloud-tpl.sgmodule` |
| PTT 跳過年齡驗證 (`ptt`) | Black-Magic-Lab | 存在 Loon 脚本行写法（http-request/response 开头），应改为 name = type=... | `fixed/auto/needs-manual/ptt.sgmodule` |
| 中国联通@${env} (`unicom-tpl`) | gsons | 残留 Loon 风格单花括号 {baseUrl}（Surge 不替换）；残留 Loon 风格单花括号 {version}（Surge 不替换） | `fixed/auto/needs-manual/unicom-tpl.sgmodule` |
| 必应@${env} (`bing-tpl`) | gsons | 残留 Loon 风格单花括号 {baseUrl}（Surge 不替换）；残留 Loon 风格单花括号 {version}（Surge 不替换） | `fixed/auto/needs-manual/bing-tpl.sgmodule` |
| 百度网盘直链@${env} (`baiduwp-tpl`) | gsons | 残留 Loon 风格单花括号 {baseUrl}（Surge 不替换）；残留 Loon 风格单花括号 {version}（Surge 不替换） | `fixed/auto/needs-manual/baiduwp-tpl.sgmodule` |
| 中国电信@${env} (`telecom-tpl`) | gsons | 残留 Loon 风格单花括号 {baseUrl}（Surge 不替换）；残留 Loon 风格单花括号 {version}（Surge 不替换） | `fixed/auto/needs-manual/telecom-tpl.sgmodule` |
| 流媒体资源嗅探@${env} (`sniff-tpl`) | gsons | 残留 Loon 风格单花括号 {baseUrl}（Surge 不替换）；残留 Loon 风格单花括号 {version}（Surge 不替换） | `fixed/auto/needs-manual/sniff-tpl.sgmodule` |
| 平安白云@${env} (`pingan-tpl`) | gsons | 残留 Loon 风格单花括号 {baseUrl}（Surge 不替换）；残留 Loon 风格单花括号 {version}（Surge 不替换） | `fixed/auto/needs-manual/pingan-tpl.sgmodule` |
| 开发示例@${env} (`demo-tpl`) | gsons | 残留 Loon 风格单花括号 {baseUrl}（Surge 不替换）；残留 Loon 风格单花括号 {version}（Surge 不替换） | `fixed/auto/needs-manual/demo-tpl.sgmodule` |
| KTV@${env} (`ktv-tpl`) | gsons | 残留 Loon 风格单花括号 {baseUrl}（Surge 不替换）；残留 Loon 风格单花括号 {version}（Surge 不替换） | `fixed/auto/needs-manual/ktv-tpl.sgmodule` |
| Threads 圖片修復 (`threads-image-fix`) | Black-Magic-Lab | 存在 Loon 脚本行写法（http-request/response 开头），应改为 name = type=... | `fixed/auto/needs-manual/threads-image-fix.sgmodule` |
| WPS@${env} (`wps-tpl`) | gsons | 残留 Loon 风格单花括号 {baseUrl}（Surge 不替换）；残留 Loon 风格单花括号 {version}（Surge 不替换） | `fixed/auto/needs-manual/wps-tpl.sgmodule` |
| 微信图片外链修复 (`wechat-image-hotlink-fix`) | bit-kitchen | 存在 Loon 脚本行写法（http-request/response 开头），应改为 name = type=... | `fixed/auto/needs-manual/wechat-image-hotlink-fix.sgmodule` |
| Harness Enhance (`harness-enhance`) | bit-kitchen | 存在 Loon 脚本行写法（http-request/response 开头），应改为 name = type=... | `fixed/auto/needs-manual/harness-enhance.sgmodule` |
| Imgur Direct Link (`imgur-direct-link`) | bit-kitchen | 存在 Loon 脚本行写法（http-request/response 开头），应改为 name = type=... | `fixed/auto/needs-manual/imgur-direct-link.sgmodule` |
| YouTube去广告 (`youtubead`) | Maasea | 使用了未声明的占位符: {{{启用调试模式}}}, {{{字幕翻译语言}}}, {{{屏蔽上传按钮}}}, {{{屏蔽选段按钮}}}, {{{歌词翻译语言}}}, {{{脚本执行引擎}}} | `fixed/auto/needs-manual/youtubead.sgmodule` |
| 流媒体解锁检测 (`stream-all`) | Rabbit-Spec | 使用了未声明的占位符: {{{UPDATE_INTERVAL}}} | `fixed/auto/needs-manual/stream-all.sgmodule` |

## 说明

- 安装：把链接复制到 Surge「模块」→ 右上角「+」→「从 URL 安装」。链接固定，自动修复更新后点「更新」即可。
- 这里只是静态体检（占位符 / 写死参数 / Loon·QuanX 残留等），不会执行模块里的脚本。
- 任意其他来源（GitHub 等）的模块仍需手动提交：新建 Issue 贴链接，或编辑 `sources.txt`。

