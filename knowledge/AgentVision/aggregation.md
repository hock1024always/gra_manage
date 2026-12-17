# 为什么同一条工具记录上报两次只出现一次？

[聚合器](../../AgentVision/aggregate.py) 在一条 Trace 内按 span_id 去重。两份内容完全一致时只保留一条。标识相同但内容不同会报冲突，不能用最后到达的内容覆盖此前证据。

在主仓运行 `python3 harness.py test`。检查 [乱序重放和冲突测试](../../tests/regression.py) 中的 test_order_and_duplicate 与 test_conflict。两者分别验证稳定输出与拒绝冲突。

适用范围为完整 JSONL 离线批次。引入增量事件或部分更新后，需要重新定义何时合并以及何时拒绝。
