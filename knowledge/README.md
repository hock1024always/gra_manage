# 共享知识

从主仓运行 `python3 harness.py search 证据` 搜索正文和 Skill。以下是建议先读的两条记录。

- [怎样判断会话是否答对](shared/evidence.md)
- [乱序上报与两种重复](AgentVision/aggregation.md)

跨仓结论放 shared，单仓结论放与 workspace.json 同名的子目录。子仓实现细节优先留在子仓，主仓记录可公开、可复核的行为。私仓名下的笔记也会公开。不要保存真实会话、内部链接和运行凭据。

每篇文章首行是标题，至少包含一个指向可核验来源的链接。可从 [模板](../templates/knowledge.md) 开始。新增 Markdown 会自动进入检索和相关仓的 route 输出。若实现已改变，重新执行复现步骤并修订旧文。已失效的内容从当前目录撤下，用 Git 历史追溯。
