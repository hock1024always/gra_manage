---
name: gra-knowledge
description: 适用于 gra_manage 跨仓知识检索、沉淀排障经验、修订失效结论和交接证据。
---

# 维护可复核的知识

从主仓运行 `python3 harness.py search 关键词`，再按 [知识目录规则](../../../knowledge/README.md) 选择已有条目或新增位置。若来自子仓，在该仓根运行 `python3 ../harness.py route` 找到工作区。

1. 追溯到源码、独立测试或可公开的上游资料。区分已经复现的结论、猜想和后续计划。输入含私有实现或原始对话时只保留可公开且能独立验证的结论。
2. 同一问题优先修订原条目。字段约定更新 [跨仓协议](../../../docs/contracts.md)，可重复的操作维护在对应 Skill，单次运行输出留在忽略目录。
3. 用 [条目模板](../../../templates/knowledge.md) 记录适用范围、证据、复现和失效条件。引用仓内相对路径。更新目录索引并运行 lint 和 search，确保下一位读者能直接复核。
