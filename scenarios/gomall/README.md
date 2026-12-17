# GoMall · 商品详情更新后仍显示旧内容

本场景用同一个商品连接运维排障和客服核实。GoMall 保持独立部署，不引入 Harness 依赖。

- [ProductCatalogService.GetProduct](../../repos/GoMall/idl/product.proto) 定义商品查询接口。
- [商品服务](../../repos/GoMall/app/product/biz/service/get_product.go) 使用含缓存的商品查询，涉及 Redis 和 MySQL。
- [网关缓存](../../repos/GoMall/config/nginx/lua/product_cache.lua) 是另一个潜在排查位置，本轮限定在服务侧。

[graph.json](graph.json) 用分域节点与绑定描述查询路径，provenance 相对于 GoMall 仓库根目录。[spans.jsonl](spans.jsonl) 模拟两轮排障和一轮客服查询，包含乱序事件。商品编号、版本号、工具输出和客服判断都是合成数据，revision 是实验字段。真实接入时需要从可信数据源取得内容版本或摘要。

运行 python3 harness.py demo 可以验证协议。加 --full 会查询私有语义层，检查证据引用的资源是否可达。当前未运行商城、写入缓存或调用模型。

接入真实流量时，由场景适配器将业务字段映射为证据。运维 Agent 与客服 Agent 分开授权，客服只访问商品服务；跨会话关联用业务对象引用，不共享原始对话。
