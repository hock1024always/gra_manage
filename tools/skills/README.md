# 项目 Skill

| 操作 | 适用时机 |
| --- | --- |
| [gra-knowledge](gra-knowledge/SKILL.md) | 从已验证的现象提炼可共享的知识，修订过期结论 |
| [gra-replay](gra-replay/SKILL.md) | 复现样例、定位证据丢失或判定异常，增加反例 |
| [gra-submodules](gra-submodules/SKILL.md) | 区分子仓代码和主仓指针，更新与验证锁定版本 |

每个 Skill 只维护一份。根目录的 .agents/skills、.codex/skills、.claude/skills 都用相对软链接指向这里，和主仓提交一起发布。推荐从主仓启动工具。只打开子仓时，可执行 `python3 ../harness.py route` 获取可直接读取的完整路径。独立克隆单个子仓不会附带主仓 Skill。

新增目录时用小写字母、数字和连字符命名。在 SKILL.md 的 YAML 头中分别用单行写 name 和 description，名称同目录，说明指出什么时候使用。正文给出输入、执行边界、验证方法和失败时的处理。按需附加 scripts 或 references。在本表登记，执行 `python3 harness.py lint`，再从目标子仓检验路由。重命名或退役时一并更新调用方与索引。
