# product-taste

一份会成长的产品设计、用户体验与 UI 经验，写成 Claude Code / Codex 可直接加载的 skill。每一条规则都来自真实项目里的一次纠正、认可或项目规范，带编号、级别、原因和来源。

## 结构

- `SKILL.md`：优先级、路由表、设计理念和通用底线。每次加载的只有这一份。
- `references/`：规则全文，按任务分成产品设计、用户体验、控件、菜单、表单、布局、媒体、画布、材质、动效、文案、可访问性、交付验证。Agent 按路由表只读需要的几份。
- `references/index.md`：全部规则的一句话索引，查重和找编号时用。
- `PROTOCOL.md`：沉淀协议，规定什么时候、怎么把新的反馈写成规则。

规则分两级：**底线**任何项目都不违反；**偏好**默认遵守，偏离要说明理由。优先级是：当次指令 > 项目设计系统 > 本 skill > 通用设计 skill。

## 安装

把仓库克隆到 skill 目录，目录名保持 `product-taste`：

```bash
git clone https://github.com/rightkey-studio/product-taste.git ~/.claude/skills/product-taste
```

Codex 等读取 `~/.agents/skills` 的工具，克隆或链接到那里即可。

想让它每次都自动加载，在全局 `~/.claude/CLAUDE.md` 加一句：

```markdown
讨论产品方案、操作流程，或做任何前端 UI 工作时，先加载 `product-taste` skill，按它的路由表读取规则并自检。
```

## 长出自己的规则

装上之后，你纠正 Agent 的结果时，它会按沉淀协议把反馈写进规则。想长成自己的版本，fork 一份再克隆你的 fork；想给这份提建议，开 Issue 或 PR。

只在自己机器上生效的约定写进 `local.md`，它不会进仓库。

你的 fork 如果是公开的，把不能外传的项目名、人名写进 `local-words.txt`（每行一个正则，`#` 开头是注释，同样不进仓库），`scripts/check.py` 会在推送前拦下它们。

## 许可证

[MIT](LICENSE)
