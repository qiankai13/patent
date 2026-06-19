# patent-cn-spec

中国专利申请文件撰写 Agent Skill（发明专利 + 外观设计专利）。

A Chinese-patent drafting skill for AI agents (Claude Code / Codex / Cowork). It helps turn an invention disclosure or a product/GUI design into CNIPA-compliant patent application documents.

## 能力 / Features

- **发明专利**：权利要求书（独立/从属，多主题模板）、说明书（技术领域/背景技术/发明内容/具体实施方式）、说明书摘要、附图说明
- **可专利性预判**：客体审查（专利法第 25/5 条、软件/算法客体化）、创造性三步法
- **附图绘制**：`scripts/patent_figures.py` 生成符合要求的黑白线条图（结构示意图/流程图/方框图/曲线图）
- **外观设计专利**：图片清单与简要说明、一案一设计与相似外观合案、动态 GUI 关键帧、局部外观、色彩保护（见 `design-patent.md`）

## 文件 / Layout

```
patent-cn-spec/
  SKILL.md              # 主入口：类型路由 + 发明专利流程
  claims-templates.md   # 权利要求多主题模板（产品/方法/用途/软件/化学）
  design-patent.md      # 外观设计专利撰写流程
  example-说明书.md      # 发明专利说明书完整范例
  scripts/
    patent_figures.py   # 专利附图（黑白线条图）生成器
```

## 安装 / Install

**Claude Code:** 复制 `patent-cn-spec/` 到 `~/.claude/skills/`

**Codex:** 复制 `patent-cn-spec/` 到 `~/.agents/skills/`（或项目内 `.agents/skills/`）

附图脚本依赖 Python 3 + matplotlib + 中文字体（如 Noto Sans CJK）。

## 免责声明 / Disclaimer

本 Skill 的产出为撰写草稿，其中的客体与创造性判断为撰写预判，不替代专业专利检索与专利代理师/律师意见。

## License

MIT
