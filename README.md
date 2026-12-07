# CSDN 技术博客写作技能

## 版本

- `v1.0.0`：原有完整技能，包含写作流程、排版、配图、事实核查和验证脚本。
- `v1.1.0`：增加口头讲解、自然提问、具体场景、作者判断和阅读节奏要求；补充章节因果关系与代码设计理由的讲解指导。
- `v1.2.0`：接入宝玉的文章配图和信息图技能，默认采用教学手绘风格，图片说明优先使用简体中文；保存统一配图偏好和依赖版本。
- `v1.3.0`：新增选题和提纲的原文核对。明确核心问题、作者主张和案例作用，暂时移开工具名与辅助案例，检查标题和章节能否覆盖原文主题或用户指定的范围。
- `v1.4.0`：逐项核对标题承诺与来源证据，沿具体对象讲清关键机制的因果关系，在实际阅读宽度下检查配图能否帮助读者更快理解正文。
- `v1.5.0`：明确要求生图必须调用 GPT（`codex-imagegen` / Codex 内置 `image_gen`，非 Codex 运行时通过 `codex exec` 调起），并将默认 `preferred_image_backend` 固定为 `codex-imagegen`；新增参考资料内化输出规范，要求吸收原文观点与技术后以自身技术视角直接成文，去除“原分享/原复盘/原作者/逐字稿”等二手转述痕迹。

`main` 保存当前维护版本。每个版本通过 Git 标签保存完整内容，可以在 GitHub 的标签页面查看和下载对应版本。

### 版本维护

每次修改技能，更新 `SKILL.md` 中的 `metadata.version`，并在上面的版本列表追加变更说明。完成验证后提交改动，新建同版本的 `vX.Y.Z` 标签，并将提交和标签推送到 GitHub。保留已有的 Git 标签和已生成的版本压缩包。更新本地安装时，核对安装目录与新版本的内容一致。

## 使用

将所选版本中的 `SKILL.md`、`references/`、`scripts/`，以及该版本附带的 `preferences/` 和 `dependencies/` 放入 Codex 技能目录下的 `csdn-learning-article-style/`。当前版本号记录在 `SKILL.md` 的 `metadata.version` 中；原版通过 `v1.0.0` 标签识别。

写作时读取 `SKILL.md`，按照其中的条件读取相关参考文件。口头讲解规范位于 `references/conversational-teaching.md`。

## 配图依赖

`dependencies/baoyu-skills.json` 记录宝玉技能的仓库、固定版本和安装目录。使用 `skill-installer` 的 `install-skill-from-github.py`，按照其中的 `revision` 和 `path` 安装两个技能。

按照 Codex 技能格式，将两个技能 `SKILL.md` 的版本字段放在 `metadata.version` 中，保留原有版本值和其他元数据。

将 `preferences/` 下对应技能的完整目录复制到用户级 `~/.baoyu-skills/`，两个技能会读取其中的 `EXTEND.md`。项目存在单独配置时，遵循宝玉技能的配置优先级。

文章配图默认使用 `sketch-notes` 和 `macaron`，独立信息图使用 `hand-drawn-edu`；默认图片语言为 `zh`。配图分工与验收流程见 `references/baoyu-visuals.md`，最终图片保存在文章的 `assets/` 中。

## 验证

使用 Codex 自带的 `skill-creator/scripts/quick_validate.py` 检查技能结构。完整文章继续使用 `scripts/validate_article.py`，参数和配图要求见 `SKILL.md`。

文风通过连续阅读检查：问题是否自然、操作是否具体、判断是否有依据、技术条件是否完整。格式检查结果与文风检查结果分别确认。
