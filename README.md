# gra_manage · AgentOps Harness

用一组固定版本的仓库，复现一次运维调查和一次 AI 客服核实。主仓管理场景绑定、组件协议和回归测试，业务服务独立部署。

工作区根目录就是 gra_manage 的 Git 根目录。四个子模块直接位于根目录，已有主仓时从根目录运行命令即可。

## 仓库分工

| 仓库 | 维护范围 |
| --- | --- |
| [gra_manage](docs/harness/README.md) | 任务路由、场景适配、跨仓协议、知识与共享 Skill |
| [OpsSemantica](OpsSemantica) · 私有 | Ontology / UModel 语义层、图、查询运行时与 CLI |
| [AgentVision](AgentVision) | Agent 轨迹采集与聚合，当前从 JSONL 离线聚合 |
| [GoMall](GoMall) | 独立电商应用，提供商品服务与基础设施上下文 |
| [onto_benchmark](onto_benchmark) | 任务、参考答案、验收器、外部基准索引 |

各子仓使用 Git submodule 锁定提交。[workspace.json](workspace.json) 管理职责与场景入口。子模块 URL 相对主仓解析，同一 GitHub 账户下可使用 SSH 或 HTTPS。

## 第一次接手项目

从 [职责与排查手册](docs/harness/README.md) 判断改哪个仓库。[知识目录](knowledge/README.md) 记录已验证结论，[Skill 目录](tools/skills/README.md) 维护可重复的操作。以下命令即使尚未初始化子仓也能使用。

```bash
python3 harness.py route AgentVision
python3 harness.py search 证据
python3 harness.py lint
```

从任一已挂载的子仓根目录运行 `python3 ../harness.py route` 可自动定位当前仓库。技能统一维护在 tools/skills，.agents、.codex 和 .claude 共用它的相对软链接。

## 快速复现

需要 Git 和 Python 3.9+，仅使用标准库。公开版无需模型密钥、容器或私有仓权限。

```bash
git clone https://github.com/hock1024always/gra_manage.git graduation_project
cd graduation_project
python3 harness.py bootstrap
python3 harness.py test
```

有 OpsSemantica 读取权限时，可以使用 SSH 克隆主仓，再运行以下命令。HTTPS 克隆也可使用已配置的 Git 凭据。

```bash
python3 harness.py bootstrap --full
python3 harness.py test --full
```

公开模式验证三个公开子仓的版本和源码入口，聚合两段会话，分别给出 catalog-ops 和 catalog-support 的判定。完整模式增加图谱遍历和断链反例。私仓保持私有，公共 CI 不需要访问令牌。

| 命令 | 用途 |
| --- | --- |
| `python3 harness.py bootstrap` | 初始化缺少的子模块并核验锁定版本，发现已有工作区改动时停止 |
| `python3 harness.py check` | 检查清单、Git 索引中的子模块版本、入口与工作区状态 |
| `python3 harness.py demo --scenario gomall` | 输出离线样例评分 |
| `python3 harness.py test` | 运行样例及回归用例，失败返回非零 |

上表命令可加 `--full`。未取得私仓权限时请使用默认模式，避免直接递归克隆。

## 第一个场景

[GoMall 商品更新后详情仍显示旧内容](scenarios/gomall/README.md)。运维会话跨两轮比较缓存和数据源，客服会话核实当前商品版本。轨迹和版本号均为合成样例，GoMall 提供源码依据。此处验证跨仓接口，尚未接入真实客服、在线告警、自动处置或大模型评分。

```text
GoMall 源码 ── 场景绑定 ── OpsSemantica（完整模式）
                   │              │
合成 Span ── AgentVision ── 证据对象可达性检查
                   │
               onto_benchmark ── 逐项判定
```

- [组件协议与扩展方法](docs/contracts.md)
- [协作规则及更新子模块](AGENTS.md)
- [公开回归工作流](.github/workflows/public.yml)
