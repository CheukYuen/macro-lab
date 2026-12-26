# 迁入的参考材料

以下材料于 2026-10-15 迁入。性质：只读参考与候选材料，未经审核，不代表研究结论、取数渠道或证据已被接受。讨论时逐条对照引用，不作为基线。

| 目录 | 来源 | 取得方式 | 内容 | 状态 |
| --- | --- | --- | --- | --- |
| `landing-zone-macro/` | invest-lab `docs/imports/landing-zone-macro/`，提交 `6534672` | 从 Git HEAD 导出；invest-lab 原件保留 | 原银行智能投顾宏观指标体系、大类资产建模、提示词、新闻事件、数据工程的萃取，附原始导出 | 候选参考；附录数值截点未证实。详见目录内 README |
| `claude-macro-framework-20261014/` | invest-lab `docs/changes/macro-framework/`（未提交） | 复制后从 invest-lab 删除 | Claude Code 会话写的设计草稿 v0、200 项指标表、模拟输出（示意数）及计算脚本 | 草稿，用户未逐项确认。见 `IMPORT.md` |
| `codex-global-macro-allocation-20261014/` | invest-lab `docs/designs/global-macro-allocation/`、`runs/macro-allocation-design-20261014/`（均未提交） | 复制后从 invest-lab 删除 | Codex 会话的全球宏观与大类资产配置详细设计（6 份）及运行记录 | proposed，待用户审阅。见 `IMPORT.md` |
| `multi-model-cn-allocation-202608/` | `/Users/leon/Stock/macro`，提交 `6a83f61`（2026-08-04） | 从 Git HEAD 导出；原仓库保留 | 五个模型回答同一提问："股债商大类分析在中国是否有用" | 原提问未存档。见 `IMPORT.md` |
| `youtube-jinweiping-20261214/` | YouTube `IEwOJB9YTfQ`（2026-12-14 上传，ACCA 2026 粤港澳大湾区 CFO 峰会） | Gemini API 分段直读 + `yt-dlp`/`ffmpeg` 抽 22 张 1080p 关键帧压缩存档（原视频未入库） | 靳卫萍《宏观地缘与经济周期》全片无断档宏观与 AI 政治经济总结、22 张关键图表及与 v0.3 框架映射 | 外部候选参考，经验规律标为待验证假设。见 `IMPORT.md` |
| `bilibili-xingziqiang-20261221/` | Bilibili `BV1fTUZzYEgn`（2026-12-21 发布，大摩闭门会 44 分 43 秒，无 PPT） | `yt-dlp` 临时拉取纯音频（未入库）+ Gemini File API（`gemini-3-flash-preview`）分段直读及二轮交叉核听 | 邢自强、蔡志鹏、Steven《2026 收官宏观策略谈》全片深度总结（美 AI 反思、1.3 万亿顺差与新兴市场、11 月数据/财政/消费税、美芯片三法案、地产深度拆解）及与 v0.3/v0.4-astra 框架映射 | 外部候选参考，预测与归因标为待验证假设。见 `IMPORT.md` |
| `wechat-liuyuanchun-20261219/` | 微信公众号 `New Economist` `uqcXOGXuLQgJfESzjqkV2w`（2026-12-19 发布，转载腾讯财经；长安讲坛第 446 期） | 静态 HTML 正文全量解析（约 2.5 万字，原件未入库）+ 筛选归档 2 张核心数据/机制图（桑基图与循环融资闭环图） | 刘元春《AI 泡沫及其消解的路径》（AI 融资与泡沫）深度结构化总结（宏观冲击与 10 月震荡六事件、六大争论主线、佩雷斯与卡瓦列罗投机增长理论、`Take-or-Pay`+表外 SPV+私募信贷闭环、五级复核与 5 项引爆开关）及与 `macro-lab` 框架/既有参考对照 | 外部候选参考，引述口径与经验规律标为待验证假设。见 `IMPORT.md` |
| `youtube-fuqiang-20261223/` | YouTube `fs_8HID7wvI`（2026-12-23 上传，新国大中文 EMBA 年度大师讲堂，1:51:53） | Gemini API（`gemini-3-flash-preview`）6 段重叠直读 + `yt-dlp`/`ffmpeg` 抽 20 张 1080p 关键帧逐张视觉核对压缩存档（原视频未入库） | 傅强《长期利率下的地缘经济学》全片无断档深度总结（长期利率与名义增长重置、中日利率交叉、40 年美债牛市与长期停滞、三代治理范式切换、美国再投资/生产率跃升与杠杆大转移、供应链 JIT→JIC、Q&A 城投债展期）及与 v0.6 框架/既有参考对照 | 外部候选参考，预测与归因标为待验证假设。见 `IMPORT.md` |

文件逐一核对：迁入的 1670 个文件（含 `.agents/skills/` 与 `skills-lock.json`），SHA-256 与来源一致。
