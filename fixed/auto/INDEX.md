# 多源模块自动体检 & 修复索引

最近检查：2027-01-01 17:40　｜　每天 09:40（北京时间）自动重跑，无需人工操作

- 全站模块：**2717**　体检有 ERROR：**20**（自动修复 **20** · 需人工 **0**）
- 模板模块：**12**（含 ${env} 等占位符，需实例化后使用，不计入问题）
- 数据来源：ForestofTime 47 个（通过 47 · 已修复 0 · 需人工 0）；可莉转换 263 个（通过 3 · 已修复 0 · 需人工 0）；LoonKissSurge 506 个（通过 1 · 已修复 0 · 需人工 0）；son.zhiaon.top 1866 个（通过 1837 · 已修复 17 · 需人工 0）；yisaings 36 个（通过 33 · 已修复 3 · 需人工 0）
- **没出现在下面表格里的模块 = 体检通过**，直接安装站里的原链接即可。
- 出现过的模块若以后被作者修好，会自动从这里消失。

## 可直接安装的已修复模块（20）

| 模块 | 作者 | 修复内容 | 安装链接 |
|---|---|---|---|
| 毒奶特供(2027年01月01日更新) (`adblock4limbo`) | elnfnoosm | Loon url request-header/response-header -> Surge [Header Rewrite]（1 条） | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/adblock4limbo.fixed.sgmodule` |
| 国内外DNS分流 (`dns-split-cn`) | zhiaon | DoH Host 映射移除 IPv6 地址（dns.alidns.com） | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/dns-split-cn.fixed.sgmodule` |
| 广告拦截&净化合集 (`blockads-2`) | 奶思 | {purifyComment} -> {{{purifyComment}}}（未声明参数，见自动补声明）；{displayUpList} -> {{{displayUpList}}}（未声明参数，见自动补声明）；{PRGG} -> {{{PRGG}}}（未声明参数，见自动补声明）；{PRRK} -> {{{PRRK}}}（未声明参数，见自动补声明）；{PRDRD} -> {{{PRDRD}}}（未声明参数，见自动补声明）；{PRSCVPT} -> {{{PRSCVPT}}}（未声明参数，见自动补声明）；{PRST} -> {{{PRST}}}（未声明参数，见自动补声明）；{PRRR} -> {{{PRRR}}}（未声明参数，见自动补声明）；{HMPR} -> {{{HMPR}}}（未声明参数，见自动补声明）；{ | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/blockads-2.fixed.sgmodule` |
| 百度贴吧去广告 (`module-34`) | Kefat | 自动补声明参数 1 个（默认值待人工确认）: per_filter_video=false | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/module-34.fixed.sgmodule` |
| 网易云音乐 (`neteasecloudmusic`) | 奶思 | {PRGG} -> {{{PRGG}}}（未声明参数，见自动补声明）；{PRRK} -> {{{PRRK}}}（未声明参数，见自动补声明）；{PRDRD} -> {{{PRDRD}}}（未声明参数，见自动补声明）；{PRSCVPT} -> {{{PRSCVPT}}}（未声明参数，见自动补声明）；{PRST} -> {{{PRST}}}（未声明参数，见自动补声明）；{PRRR} -> {{{PRRR}}}（未声明参数，见自动补声明）；{HMPR} -> {{{HMPR}}}（未声明参数，见自动补声明）；{PRMST} -> {{{PRMST}}}（未声明参数，见自动补声明）；{PRCN} -> {{{PRCN}}}（未声明参数，见自动补声明）；自动补声明参数 9 个（默认值待人工确认）: HMPR=60、PRCN | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/neteasecloudmusic.fixed.sgmodule` |
| 哔哩哔哩 (`bilibili-4`) | 奶思 | {purifyComment} -> {{{purifyComment}}}（未声明参数，见自动补声明）；{displayUpList} -> {{{displayUpList}}}（未声明参数，见自动补声明）；自动补声明参数 2 个（默认值待人工确认）: displayUpList=false、purifyComment=false | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/bilibili-4.fixed.sgmodule` |
| AD ByeBye+ 2.x (`all-in-one-2-x`) | @hututu0 & Everyone in the community | 自动补声明参数 6 个（默认值待人工确认）: displayUpList=false、logLevel=off、optimizeRequest=false、per_filter_video_thread=false、purifyComment=false、sponsorBlock= | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/all-in-one-2-x.fixed.sgmodule` |
| 🍟 Fries: 🌐 DNS enhanced (`dns-2`) | VirgilClyne | DoH Host 映射移除 IPv6 地址（dns.google, cloudflare-dns.com, 1dot1dot1dot1.cloudflare-dns.com, one.one.one.one, dns.alidns.com, dns.twnic.tw, ordns.he.net） | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/dns-2.fixed.sgmodule` |
| 🍟 Fries: 🌐 DNS enhanced β (`dns-beta`) | VirgilClyne | DoH Host 映射移除 IPv6 地址（dns.google, cloudflare-dns.com, 1dot1dot1dot1.cloudflare-dns.com, one.one.one.one, dns.alidns.com, dns.twnic.tw, ordns.he.net） | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/dns-beta.fixed.sgmodule` |
| AppRemoveAds (`appremoveads`) | gys619 | {purifyComment} -> {{{purifyComment}}}（未声明参数，见自动补声明）；{displayUpList} -> {{{displayUpList}}}（未声明参数，见自动补声明）；自动补声明参数 4 个（默认值待人工确认）: displayUpList=false、logLevel=off、purifyComment=false、sponsorBlock= | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/appremoveads.fixed.sgmodule` |
| [Sukka] Local DNS Mapping (`local-dns-mapping`) | BlackSpacee | DoH Host 映射移除 IPv6 地址（dns.alidns.com） | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/local-dns-mapping.fixed.sgmodule` |
| GeneralSettings (`generalsettings`) | gys619 | DoH Host 映射移除 IPv6 地址（dns.google, cloudflare-dns.com, 1dot1dot1dot1.cloudflare-dns.com, one.one.one.one, dns.alidns.com, dns.twnic.tw, ordns.he.net） | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/generalsettings.fixed.sgmodule` |
| VidHub替换user-agent (`vidhub-user-agent`) | anyehttp | {{{https://}}} -> {{{添加URL正则}}}（默认值匹配参数名）；{{{name}}} -> {{{添加hostname}}}（默认值匹配参数名） | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/vidhub-user-agent.fixed.sgmodule` |
| YouTube去广告 (`youtubead`) | Maasea | 自动补声明参数 6 个（默认值待人工确认）: 启用调试模式=false、字幕翻译语言=off、屏蔽上传按钮=true、屏蔽选段按钮=true、歌词翻译语言=off、脚本执行引擎= | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/youtubead.fixed.sgmodule` |
| 网络接口信息 (`interface-info-ncompact`) | @xream https://t.me/zhetengsha | icon=wifi.router&icon-color=#6699FF -> icon={{{ICON}}}；STYLE=ncompact -> STYLE={{{STYLE}}} | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/interface-info-ncompact.fixed.sgmodule` |
| 流媒体解锁检测 (`stream-all`) | Rabbit-Spec | 自动补声明参数 1 个（默认值待人工确认）: UPDATE_INTERVAL=60 | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/stream-all.fixed.sgmodule` |
| 网络接口信息 (`interface-info-normal`) | @xream https://t.me/zhetengsha | icon=wifi.router&icon-color=#6699FF -> icon={{{ICON}}}；STYLE=normal -> STYLE={{{STYLE}}} | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/interface-info-normal.fixed.sgmodule` |
| 百度网盘精简 (`yisaings__baidupan__baidupan`) | yisaings | 自动补声明参数 4 个（默认值待人工确认）: home=false、mine=false、popup=false、splash=false | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/yisaings__baidupan__baidupan.fixed.sgmodule` |
| 哔哩哔哩精简 (`yisaings__bilibili__bilibili`) | yisaings | {{home_splash}} -> {{{home_splash}}}；{{home_banner}} -> {{{home_banner}}}；{{home_game}} -> {{{home_game}}}；{{home_mall}} -> {{{home_mall}}}；{{home_publish}} -> {{{home_publish}}}；{{home_live}} -> {{{home_live}}}；{{home_hot}} -> {{{home_hot}}}；{{home_popup}} -> {{{home_popup}}}；{{home_search_hot}} -> {{{home_search_hot}}}；{{home_tab_other}} -> {{{home_tab_oth | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/yisaings__bilibili__bilibili.fixed.sgmodule` |
| Holivator 自动签到 (`yisaings__holivator__holivator`) | yisaings | {{账号}} -> {{{账号}}}；{{密码}} -> {{{密码}}} | `https://raw.githubusercontent.com/PurrDuet/Smt/main/fixed/auto/yisaings__holivator__holivator.fixed.sgmodule` |

## 自动修复搞不定、需人工（0）

（无）

## 说明

- 安装：把链接复制到 Surge「模块」→ 右上角「+」→「从 URL 安装」。链接固定，自动修复更新后点「更新」即可。
- 这里只是静态体检（占位符 / 写死参数 / Loon·QuanX 残留等），不会执行模块里的脚本。
- 任意其他来源（GitHub 等）的模块仍需手动提交：新建 Issue 贴链接，或编辑 `sources.txt`。
- 想加整个仓库作为收录源：编辑 `sources.json`（GitHub 仓库源，自动列树抓取）。

