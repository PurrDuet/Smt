# 自动补声明参数复核清单

最近检查：2026-12-30 17:15　｜　下面参数的默认值是自动推断的，装之前请人工确认一遍；确认无误后可以删掉这一行所在的条目。

| 模块 | 参数 | 推断默认值 | 推断依据 |
|---|---|---|---|
| `all-in-one-2-x` | `displayUpList` | `false` | 开关类参数名，默认关闭最安全 |
| `all-in-one-2-x` | `logLevel` | `off` | 同名参数在 blockads-2 中的声明 |
| `all-in-one-2-x` | `optimizeRequest` | `false` | 无法推断类型，默认 false（关闭最安全），待人工确认 |
| `all-in-one-2-x` | `per_filter_video_thread` | `false` | 开关类参数名，默认关闭最安全 |
| `all-in-one-2-x` | `purifyComment` | `false` | 开关类参数名，默认关闭最安全 |
| `all-in-one-2-x` | `sponsorBlock` | `` | 同名参数在 blockads-2 中的声明 |
| `appremoveads` | `displayUpList` | `false` | 开关类参数名，默认关闭最安全 |
| `appremoveads` | `logLevel` | `off` | 同名参数在 blockads-2 中的声明 |
| `appremoveads` | `purifyComment` | `false` | 开关类参数名，默认关闭最安全 |
| `appremoveads` | `sponsorBlock` | `` | 同名参数在 blockads-2 中的声明 |
| `bilibili-4` | `displayUpList` | `false` | 开关类参数名，默认关闭最安全 |
| `bilibili-4` | `purifyComment` | `false` | 开关类参数名，默认关闭最安全 |
| `blockads-2` | `HMPR` | `60` | 全大写常量名，推断为数字（秒），取保守值 60 |
| `blockads-2` | `PRCN` | `60` | 全大写常量名，推断为数字（秒），取保守值 60 |
| `blockads-2` | `PRDRD` | `60` | 全大写常量名，推断为数字（秒），取保守值 60 |
| `blockads-2` | `PRGG` | `60` | 全大写常量名，推断为数字（秒），取保守值 60 |
| `blockads-2` | `PRMST` | `60` | 全大写常量名，推断为数字（秒），取保守值 60 |
| `blockads-2` | `PRRK` | `60` | 全大写常量名，推断为数字（秒），取保守值 60 |
| `blockads-2` | `PRRR` | `60` | 全大写常量名，推断为数字（秒），取保守值 60 |
| `blockads-2` | `PRSCVPT` | `60` | 全大写常量名，推断为数字（秒），取保守值 60 |
| `blockads-2` | `PRST` | `60` | 全大写常量名，推断为数字（秒），取保守值 60 |
| `blockads-2` | `displayUpList` | `false` | 开关类参数名，默认关闭最安全 |
| `blockads-2` | `purifyComment` | `false` | 开关类参数名，默认关闭最安全 |
| `module-34` | `per_filter_video` | `false` | 开关类参数名，默认关闭最安全 |
| `neteasecloudmusic` | `HMPR` | `60` | 全大写常量名，推断为数字（秒），取保守值 60 |
| `neteasecloudmusic` | `PRCN` | `60` | 全大写常量名，推断为数字（秒），取保守值 60 |
| `neteasecloudmusic` | `PRDRD` | `60` | 全大写常量名，推断为数字（秒），取保守值 60 |
| `neteasecloudmusic` | `PRGG` | `60` | 全大写常量名，推断为数字（秒），取保守值 60 |
| `neteasecloudmusic` | `PRMST` | `60` | 全大写常量名，推断为数字（秒），取保守值 60 |
| `neteasecloudmusic` | `PRRK` | `60` | 全大写常量名，推断为数字（秒），取保守值 60 |
| `neteasecloudmusic` | `PRRR` | `60` | 全大写常量名，推断为数字（秒），取保守值 60 |
| `neteasecloudmusic` | `PRSCVPT` | `60` | 全大写常量名，推断为数字（秒），取保守值 60 |
| `neteasecloudmusic` | `PRST` | `60` | 全大写常量名，推断为数字（秒），取保守值 60 |
| `stream-all` | `UPDATE_INTERVAL` | `60` | 全大写常量名，推断为数字（秒），取保守值 60 |
| `yisaings__baidupan__baidupan` | `home` | `false` | 无法推断类型，默认 false（关闭最安全），待人工确认 |
| `yisaings__baidupan__baidupan` | `mine` | `false` | 无法推断类型，默认 false（关闭最安全），待人工确认 |
| `yisaings__baidupan__baidupan` | `popup` | `false` | 无法推断类型，默认 false（关闭最安全），待人工确认 |
| `yisaings__baidupan__baidupan` | `splash` | `false` | 无法推断类型，默认 false（关闭最安全），待人工确认 |
| `youtubead` | `启用调试模式` | `false` | 同名参数在 blockads-2 中的声明 |
| `youtubead` | `字幕翻译语言` | `off` | 同名参数在 blockads-2 中的声明 |
| `youtubead` | `屏蔽上传按钮` | `true` | 同名参数在 blockads-2 中的声明 |
| `youtubead` | `屏蔽选段按钮` | `true` | 同名参数在 blockads-2 中的声明 |
| `youtubead` | `歌词翻译语言` | `off` | 语言类参数，off=不翻译 |
| `youtubead` | `脚本执行引擎` | `` | 无法推断有效值（脚本本身不读取该参数），留空待人工确认 |

