# gra_manage · Agent 工作入口

从工作区根目录启动。根仓维护跨仓约定、适配器和回归。先识别要改变的行为，再进入拥有该行为的仓库。

## 导航

1. 以当前任务为准，从 [机器清单](workspace.json) 获取职责和路径。执行 `python3 harness.py route 仓库名` 可列出局部入口及可复用资料。
2. 进入目标仓后先读该目录的 AGENTS.md，缺省时读 README.md。实现行为以锁定源码和可复现测试为据。跨仓字段见 [协议](docs/contracts.md)。若文档冲突，记录差异并修订对应来源。
3. 查既有结论用 `python3 harness.py search 关键词`。按需打开 [共享 Skill](tools/skills/README.md) 中的工作流程。子仓根目录可用 `python3 ../harness.py route`。

| 任务 | 责任位置 |
| --- | --- |
| 对象关系、查询深度、CLI | OpsSemantica |
| 轨迹接入、会话重建 | AgentVision |
| 商城功能、接口和实际服务 | GoMall |
| 任务、黄金答案、独立评分 | onto_benchmark |
| 场景绑定、端到端反例、知识和开发流程 | gra_manage 的 scenarios、tests、knowledge、tools/skills |

## 交付

- 工作前看 git status 和 git submodule status，保留局部修改。更新版本遵循 [子仓协作流程](tools/skills/gra-submodules/SKILL.md)。
- 改行为要有能失败的测试。资料修改运行 `python3 harness.py lint`，跨仓改动运行 `python3 harness.py test`，涉及私有语义层加 --full。
- 只将可公开的脱敏记录写入主仓。区分合成回放、在线实测和计划，说明未验证项。参考答案与被测 Agent 隔离，真实处置需要授权和回退方案。
- 详细职责、知识更新和交接要求见 [Harness 手册](docs/harness/README.md)。不要把长期规则保存在单次会话里。
