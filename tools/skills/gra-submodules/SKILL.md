---
name: gra-submodules
description: 适用于 gra_manage 初始化子仓、诊断 gitlink 偏移、更新已验证的子仓版本和跨仓交付。
---

# 更新子仓版本

1. 在主仓执行 `git submodule status` 和 `git status -sb`。对目标子仓执行 `git -C 仓库名 status -sb`，先分清尚未初始化、未提交改动和指针偏移。不要强制切走本地工作。
2. 初次拉取用 `python3 harness.py bootstrap`。私仓可用时加 --full。若只想恢复锁定版本，确认现有提交已有分支保留且工作区干净后，执行 `git submodule update --init -- 仓库名`。
3. 开发时在子仓从锁定版本创建分支，读局部说明并运行对应测试。提交后回主仓，仅暂存目标子仓指针。对比 `git diff --cached --submodule=log`，运行 `python3 harness.py test`，涉及私仓时加 --full。
4. 交付前核实目标子仓提交可以从远端获取。只有任务授权发布才推送，先子仓后主仓。说明旧版、新版、验证结果及未覆盖项。回退时选择已知可用的旧指针，重新回归。
