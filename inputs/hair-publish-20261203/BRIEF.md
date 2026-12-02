# 发布v5并删除旧框架（日常路径），保全所有完整文稿与分析

用户2026-12-03 00:16明确：写入数据库，把之前旧的删掉，保留之前每一篇完整文稿和分析。此为当前最高任务。不再写新文案、不做研究、不以未确认状态冻结发布；允许将v5作为现行框架入库，但TRIAL仍内部演练，不伪称真实顾客或传播效果通过。只改本项目。

## 本轮输入
本仓inputs/hair-publish-20261203/：FRAMEWORK.md MOTHER.md TRIAL.md CHANGES.md为独审通过v5；OLD_FILES-1.json与OLD_FILES-2.json合并键值后为本机旧文件原文映射；OLD_METADATA.json为路径hash/标题；REGISTRY.json为真实已纠C06调用清单；NOTION_OLD.json为相关Notion页fetch原文及子page结构；FILE_INVENTORY.json为项目文件路径/hash/大小。

## 交付范围：你在桥接仓生成发布包，不直接连Notion/E-Made
仅允许 migration-publish-20261203/{transform.py,plan.json,verify.py,TEST_REPORT.md}，另任务result。主控收取代码审查后本机运行transform到staging，再实际执行两库写入/删除并读回。你不能去改E-Made、Notion、inputs、任何API或密钥/配置。代码用Python3标准库，只读给定input-dir、写给定output-dir，不网络/命令/环境/删除/覆盖源。参数--input-dir --output-dir，必须可移植。

## 最稳妥的内容保全策略（不要擅自抽掉历史分析）
1 新框架覆盖原址 C端内容/创作系统/C端统一创作系统.md。原旧主文完整保存到 C端内容/历史文稿与分析/旧入口完整记录_20261127.md，头部注明历史非现行规则；原字节作为正文子串逐字保留，不重写旧分析。
2 新母版 C端内容/创作系统/黑桃约会系列_高智感逐句母版.md；新演练 C端内容/创作系统/黑桃约会系列_豹纹内部演练.md；新增 C端内容/创作系统/v5发布说明.md（仅迁移/出处/原文归纳效果边界，不含任务流水）。原v5三份除发布状态与本地链接改为上述真实路径、CHANGES指发布说明外，正文完整保留。发布状态变“用户已授权入库，2026-12-03现行框架；效果仍未验证”。MOTHER18标题/原句/槽位/承接逐字不得变。TRIAL仍内部演练非用户已验证案例。不要自动采纳独审那5建议另改正文。
3 下列7旧框架日常路径删除，**纯规则1份只入备份不另放数据库；其余6份是混合分析，必须原文完整存到历史文稿与分析/下，不能选择性丢掉原文/案例/分析段**。历史保留页用清楚非现行规则标题与首段+原始完整原文（不要动原文行内任何字节）；所有旧“必须/框架”等只在历史证据语境，不参与当前规则检索。
 - C端内容/C端视频创作规则.md （纯规则，delete after backup）
 - C端内容/C端文稿精准产出标准.md → 历史文稿与分析/七篇功能分析与旧标准原文.md
 - C端内容/黑桃9独立创作体系与产出验收.md → 历史文稿与分析/七篇学习卡与历史示范全文.md
 - C端内容/黑桃9_创作系统逆向研究_第一版.md → 历史文稿与分析/七条逆向分析原文.md
 - C端内容/黑桃9_C端视频创作系统_整合版_v1.md → 历史文稿与分析/早期案例研究与整合记录全文.md
 - C端内容/创作系统/黑桃9_C端统一创作系统_V2.md → 历史文稿与分析/V2历史证据与案例约束原文.md
 - C端内容/创作系统/黑桃9_C端统一创作系统_V2.1_九条证据版.md → 历史文稿与分析/九条音画研究与逐句分析全文.md
所有历史路径前缀均 C端内容/历史文稿与分析/。不要删除素材库/七原稿/任何逐字稿ASR/音画分析/数据复盘/22版本研究/11版本研究/第10-11/原作者系列台账/成品文稿/候选文稿。主控备份完整OLD_FILES两分片，无需你创建重复大备份。
4 新增 C端内容/创作系统/完整文稿与分析索引.md，列出新三份和保留的源分析、历史迁移映射，原数据变动C06归思远不回退。读取FILE_INVENTORY从中筛选成品/候选/素材/逐字/分析/研究等所有相关文件清单（可分组别全文转抄），确保每一篇可找到；不把数据库所有141目录条目都叫已审原声。
5 REGISTRY最小更新：entrypoint保持原主文件；notion主id保持；required_entry_markers改为v5正文可命中标志、status current_rules与approved用户发布授权不等文稿效果验证；sources添加母版/演练/索引/历史路径对应status(research/reference/example/historical_analysis，不造approved定稿)，更新主文sha；保留原sample_registry全部22条及归属纠正不动、所有approved完整稿条目、旧revision_history追加一条；boundaries/workflow若与新文件明显冲突只最小必要改动并记录，不扩展其它配置。顶层加 retired_paths和preserved_history映射帮助调用，不把旧rules激活。source sha匹配staged内容。
6 本地broken links：移走旧文件可能有人指向旧路径，plan.json要给old→new映射用于主控更新索引链接。transform只能调整它新写的各md内链接，不能无授权扫改全部原文。v5链接改为同目录真实文件；历史文件的旧原文需原字保留，不改旧正文，只加首段当前链接。

## Notion部署计划（你只plan不直接写）
原主页面ID 3ff7e10be9a38194be36dc7437286ea1 原址替换为新框架正文，完整保留fetch中直属child页/数据库标签，不丢原01-06枢纽和历史证据child。新建母版/演练/完整稿分析索引/发布说明在现有主页下，链接替换为新页id由主控完成。
纯规则页2个移Trash（主控需对exact list获确认）：C端视频创作规则 3fd7e10be9a381549cb4fc2f78bf6354；历史摘要黑桃整合v1.0 3fe7e10be9a38158aac1d905a47bc0be。若页含child/唯一分析不得Trash。
混合旧页6个完整保留正文，改标题“历史文稿与分析｜…”、首段说明“v5已替代其规则，不作为现行入口”，移动至04原始证据枢纽（4057e10be9a3811c8cf5fb348f3fadf6）即可，不丢任何正文：精准产出标准3fd7…81a3a619e5015c9e48c5、独立体系3fd7…81c08b03cfc71221245a、逆向3fd7…8170baedf07ce90f5685、整合v1.1 3fe7…81569c1fd653a2f1ce7a、V2 3ff7…81d8b215e86082d8b842，V2.1页可能已trash/不可见则本轮不delete，保留本地逐句分析并新增历史全文Notion子页供回查。实际full uuid从NOTION_OLD查，无其它页面删除权限。
旧主页面有分析段，要新建“旧入口历史分析完整记录”到04，完整保留旧content(不要带child指向使之移动)再原址替换新框架。

## 必须测试与输出
plan.json明列write_files（路径、staged文件名、kind）、delete_local_paths（7准确路径）、preserve_map、notion_deploy/move/trash ids和每项原因，不执行删除。
transform生成out/files/下目标结构、plan.json；verify读取输入+staged核：除指定新三稿的状态/链接外正文稳定；母版72字段0diff；6混合+旧主的完整原文逐字仍为新历史文件子串；注册表sample_registry/approved稿状态与历史未动；C06思远；links新三稿无失效；全部delete都已备份且混合都有preserve；FILE_INVENTORY任意文稿/分析不得出现delete列表除明列保全7；输出sha记录与真实tests，失败不覆盖为成功无历史。你必须实际跑transform和verify、自行修常规问题，result记录命令pass/fail；若大小问题分块写脚本不要一口写长文件。

此任务不评价视频吸引力，不重写已批准候选正文，不把迁移当作者原片全核。不买额度、不改其它私库、不嵌套派工。返回≤500字实际脚本/清单/测试/风险即可。
