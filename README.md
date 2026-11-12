# CSDN 技术博客写作技能

## 版本

- `v1.0.0`：原有完整技能，包含写作流程、排版、配图、事实核查和验证脚本。
- `v1.1.0`：增加口头讲解、自然提问、具体场景、作者判断和阅读节奏要求；补充章节因果关系与代码设计理由的讲解指导。

`main` 保存当前维护版本。每个版本通过 Git 标签保存完整内容，可以在 GitHub 的标签页面查看和下载对应版本。

## 使用

将所选版本中的 `SKILL.md`、`references/` 和 `scripts/` 放入 Codex 技能目录下的 `csdn-learning-article-style/`。当前版本号记录在 `SKILL.md` 的 `metadata.version` 中；原版通过 `v1.0.0` 标签识别。

写作时读取 `SKILL.md`，按照其中的条件读取相关参考文件。口头讲解规范位于 `references/conversational-teaching.md`。

## 验证

使用 Codex 自带的 `skill-creator/scripts/quick_validate.py` 检查技能结构。完整文章继续使用 `scripts/validate_article.py`，参数和配图要求见 `SKILL.md`。

文风通过连续阅读检查：问题是否自然、操作是否具体、判断是否有依据、技术条件是否完整。格式检查结果与文风检查结果分别确认。
