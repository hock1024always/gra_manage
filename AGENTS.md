# gra_manage 协作入口

先看 README、workspace.json、目标子仓的 AGENTS.md 或 README。主仓维护场景适配、回归与协议。运行时改动回到 OpsSemantica，采集和聚合回到 AgentVision，业务改动回到 GoMall，判定与基准回到 onto_benchmark。

## 工作顺序

1. 用 git status -sb、git submodule status 和子仓 git status 检查已有工作。首次使用运行 python3 harness.py bootstrap，私仓可用时加 --full。
2. 进入目标子仓，从锁定版本创建任务分支。子模块初始化后可能处于 detached HEAD，先建分支再开发。保留他人未提交工作。
3. 在子仓执行对应单测，提交子仓变更。回主仓后显式 git add repos/仓库名，运行 python3 harness.py test，涉及图谱时加 --full。check 对照暂存区的 gitlink，允许发布前验证下一组版本。
4. 发布时先让子仓提交在其远端可取，再提交主仓指针与协议改动。用 git diff --cached --submodule=log 审阅。禁止把本地未发布的提交写成远端依赖。
5. 跟随主仓更新时先核对子仓状态。确认没有独立工作后，用 git submodule update --init -- repos/仓库名 切换到指定版本。避免批量追踪默认分支或强制重置。

## 交付检查

- 主仓与公开子仓只使用合成数据或已脱敏样例。私有源文件、访问凭据、真实会话和环境文件不得进入公开提交。
- 改动协议时增加至少一个能区分正确与错误行为的用例。报告区分离线回放、在线实测和计划能力。
- 不从待测 Agent 读取参考答案，保留独立验收。真实处置需显式授权并有恢复方案。
