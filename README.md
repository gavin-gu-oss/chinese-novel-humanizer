# Chinese Novel Humanizer（中文小说去 AI 味与活人感精修 Skill）

一套专为中文长篇网文、历史虚构与权谋/科幻脑洞小说设计的 **Agent Skill** 与本地自检工具。

融合三大开源去 AI 味项目的方法论，并结合现代中文神经网络 AI 检测器（如腾讯朱雀）的困惑度与突发性对抗实证，聚焦消除叙述层模型腔、恢复段落呼吸感与人物对白声口。

## 方法论来源

- **`blader/humanizer`**：去舞台腔、砍掉“不是X，而是Y”的伪深刻与强行三段式升华
- **`op7418/Humanizer-zh`**：中文语法净身（长定语、“进行+动词”、被字句堆叠）与克制边界
- **`KKKKhazix/human-writing`**：小说专精的戏剧因果门槛、去“动作后重复情绪翻译”与对白豁免原则
- **腾讯朱雀实测对抗规律**：纯动作 + 口语对白压低 AIGC 值；严禁 AI 代写大段回忆抒情、破折号长解释与跨章总结

## 仓库结构

```text
chinese-novel-humanizer/
├── SKILL.md               # Agent Skill 完整指令集（支持 Claude Code / Gemini / Cursor 等）
├── scripts/
│   └── self_check.py      # 零依赖 Python 3 中文去 AI 味硬指标自检脚本
├── LICENSE                # MIT License
└── README.md
```

## 快速使用

### 1. 作为 Agent Skill 安装

将本仓库的 `SKILL.md`（及 `scripts/` 目录）放入你所用 AI 助手的 Skills 目录，或使用标准 Skill 安装命令：

```bash
npx skills add gavin-gu-oss/chinese-novel-humanizer
```

安装后，直接对 AI 说：

- “按 `chinese-novel-humanizer` 标准审校这一章，标出模型指纹并改写叙述层”
- “帮我把这段粗纲扩成纯动作+口语对白的底稿，不要写大段心理独白和文学润色”

### 2. 运行本地自检脚本

`scripts/self_check.py` 无需任何第三方依赖（Python 3.8+），会自动剥离引号内的人物对白，仅对叙述层做机器特征扫描：

```bash
python3 scripts/self_check.py path/to/chapter.md
```

检查项与默认阈值：

| 指标 | 建议阈值 | 说明 |
|---|---|---|
| 叙述单句段占比 | `<= 25%` | 防止 AI 碎片化单句成段 |
| 叙述句长标准差 | `>= 14.0` | 保持长短句交错的突发性（Burstiness） |
| 静默留白词 | `<= 2` 次/章 | 统计“沉默了 / 没说话 / 看了很久”等 |
| 叙述层破折号 | `<= 2` 处/章 | 冲刺极限绿区建议压至 `0` 处 |
| 三模型高危指纹 | `0` 命中 | 分别排查 Claude / ChatGPT / Gemini 常见腔调 |

## 人机协作边界建议

- **适合交给 AI**：动作与对白底稿、场景冲突卡、史料与设定连续性核对、叙述层模型指纹清理。
- **建议作者亲写或口述**：跨时空感慨、大段内心独白、决定人物魂魄的关键金句与最终口语定稿。

## License

[MIT](./LICENSE)
