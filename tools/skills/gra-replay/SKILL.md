---
name: gra-replay
description: 适用于 GoMall 运维与客服的离线回放、工具证据缺失排查和评测反例设计。
---

# 从失败项追踪到责任仓

在主仓运行 `python3 harness.py demo --scenario gomall`。有私仓权限且需要核实图可达性时加 --full。若版本检查失败，先检查子仓状态，保留本地工作。样例输入和服务实现的关系见 [场景说明](../../../scenarios/gomall/README.md)。

- 找不到源码或绑定，核对 graph.json 的 provenance 和 GoMall 中的文件路径。
- 会话不完整，执行 `python3 AgentVision/aggregate.py < scenarios/gomall/spans.jsonl`，按 trace_id 核对根和 parent_id，再查 TOOL 的 evidence_id。
- 仅完整模式失败，核对场景起点、边方向及证据实体是否在查询深度内。
- 聚合正确但判定异常，检查 onto_benchmark 的任务与独立验收器。参考答案仅供评测侧使用。

把可复现的故障写成 [反例](../../../tests/regression.py)。例如保留正确结论但移除缓存证据，断言运维失败且客服仍通过。用 `python3 harness.py test` 验证，并注明是否覆盖图谱检查。离线结果不代表真实业务已恢复。
