# 跨仓协议 v1

## 责任边界

场景适配层拥有业务对象到部署资源的绑定。业务应用无需依赖 AgentVision 或图谱代码。领域无关的组件通过独立命令交换 UTF-8 JSON，主仓负责进程编排。gitlink 是唯一版本锁，清单登记职责、入口和场景起点。

| 数据 | 生产方 | 消费方 | 约束 |
| --- | --- | --- | --- |
| graph.json | 场景适配层 | 语义 CLI | nodes 含唯一 id 和 domain，edges 含 source、target、relation、provenance |
| spans.jsonl | 场景样例或采集适配器 | AgentVision | 一个 JSON 对象一行，含 session_id、trace_id、span_id、kind，子节点有 parent_id |
| Session JSON | AgentVision | 主仓、验收器 | 会话 ID 映射到多轮数组，每轮含 trace_id、root、spans |
| 证据 | TOOL | 图谱检查、验收器 | evidence_id 引用一次观测，entity 指向图节点，status 记录工具结果 |
| 任务与评分 | onto_benchmark | 回归入口 | tasks.json 声明问题与会话，gold.json 独立定义判定；输出每任务 passed 和 checks |

每轮一个 CHAT 根，同一轮的 Span 可以乱序上报。完全重复记录去重，标识冲突、孤儿节点和环路拒收。当前聚合器按标识排序，仅用于离线比较，不推断因果时序。

完整回放检查每项证据的对象在起点两跳范围内可达，并核对图中引用的源码路径存在。可达性不保证证据内容真实。GoMall 的 revision 与 claim 属于本场景，只有对应验收器解释。

## 新增场景

1. 在 scenarios 下添加场景目录，提供 graph.json、spans.jsonl、数据来源和合成范围说明。
2. 在 onto_benchmark/cases 下增加同名任务和参考答案。若涉及新判据，扩展验收器并提供失败示例。
3. 在 workspace.json 的 scenarios 登记应用和起点。新的应用子仓同时登记 Git 子模块与入口。
4. 用 python3 harness.py demo --scenario 场景名 验证，添加专属测试。现有 tests/regression.py 针对 GoMall，新增场景应保留这组回归。

## 后续验证

接入实时采集后记录 incident_id、对象版本、观测窗口、来源和 Skill 版本。处置恢复由单独的业务探针验证。模型评估用来分析证据是否支持结论，不能代替环境检查。Skill 候选需要用未参与生成的任务及历史反例验证后再发布。
