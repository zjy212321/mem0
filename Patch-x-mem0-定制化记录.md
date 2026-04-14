# 系统改造升级文档（按重要性优先级排列）

本次系统改造按“重要性优先级”重排，整体抽象为「核心能力升级 → 架构增强 → 工程优化 → 辅助能力」四大模块，具体内容如下：

# 一、核心能力升级（最重要｜决定系统本质变化）

## 1\. Memory 认知层升级（最大核心改造）

这是这次改造的本质变化：Memory 从“文本存储”变成“结构化事实系统”

### 1\. Fact 结构化输入（重大升级）

```json
{
  "content": "...",
  "user_id": "...",
  "category": "..."
}
```

- 支持 metadata

- 不再只依赖 text/fact

- memory 进入“数据流化”

### 2\. Fact Index 映射系统（关键设计）

```json
{"index": 0, "content": "..."}
```

机制：

- LLM 只处理 content

- 系统通过 index 回查 metadata

解决核心问题：

LLM ≠ 数据库系统 → 用 index 解耦两者

### 3\. Memory Update Prompt v1\.0（稳定性核心）

新增严格结构：

ADD / UPDATE / DELETE / NONE

UPDATE 必须绑定 old\_memory

fact\_index 强约束

价值：

- 降低 LLM 输出漂移

- memory 操作一致性大幅提升

### 4\. Prompt Override 能力（动态策略）

prompt: Optional\[str\]

优先级：

- API prompt（最高）

- config prompt

- default prompt

价值：

- 不同业务可切换 memory 策略

- memory 系统变“可编程”

### 5\. metadata merge 机制（事实级增强）

combined\_metadata = api\_metadata \+ fact\_metadata

价值：

- 每条 fact 都可携带上下文信息

- memory 不再只是 text，而是“结构化事件”

# 二、服务架构升级（高并发 \+ 生产化）

## 2\. Async Memory Pipeline（架构级升级）

新增：

- AsyncMemory 主系统

- async memory ingestion

- async search pipeline

流程升级：

1. fact preprocessing
        

    - normalize

    - index mapping

    - metadata map

2. embedding 并行处理
       

    - asyncio\.gather\(\.\.\.\)

3. LLM update 输入结构化
        

    - indexed facts \+ system prompt

本质变化：

memory 从 “同步调用链” → “异步数据管道系统”

## 3\. 新 API：生产级接口

### POST /memories\_async

异步写入 memory

embedding \+ LLM \+ graph 并行

### POST /search\_async

向量 \+ filter \+ metadata hybrid search

支持 AND / OR / NOT

本质：

从 SDK → 独立 memory service

## 4\. Server 架构升级

- AsyncMemory 全局实例化

- API Key 默认化（patchx）

- Neo4j 默认关闭（性能优先）

# 三、存储与索引系统升级（性能核心）

## 5\. PostgreSQL / PGVector 优化（生产级重点）

### 新增字段

- created\_at

- updated\_at

### 自动更新时间

trigger 自动维护 updated\_at

### 索引体系升级（关键）

1. JSONB GIN index
        

    - GIN\(payload\)

    - 加速 metadata 查询

2. 动态 B\-tree 索引
        

    - user\_id / agent\_id / run\_id

    - \(payload \-\&gt; \&\#39;user\_id\&\#39;\)

    - 从 full scan → index scan

本质变化：

memory store 从“实验数据库” → “可规模化检索系统”

## 6\. Docker / 生产调优（偏工程但重要）

- shared\_buffers = 120GB

- work\_mem = 64MB

- max\_parallel\_workers = 64

- max\_connections = 200

目标：

支持高并发 memory ingestion

# 四、模型与Embedding层改造

## 7\. OpenAI / LLM 控制增强

### timeout 控制

timeout: Optional\[float\]

防止请求卡死

## 8\. embedding 兼容修复

移除 dimensions 参数

解决 API 不兼容问题

# 五、接口与文档层（交付能力）

## 9\. API 文档体系完善

新增：

- async memory API spec

- search API spec

- metadata filter 规则

- logical operators（AND/OR/NOT）

价值：

mem0 已经具备“对外交付能力”

# 六、测试与验证（辅助能力）

- test\_new\_format\.py（新 fact 格式验证）

- test\_simple\.py（normalize 回归测试）

# 七、辅助优化（较次要但必要）

- 10\. OpenAILLM / SDK 修复
        

    - timeout 透传

- 11\. API Key 默认化
        

    - patchx 用于快速部署

- 12\. Neo4j 默认关闭
       

    - graph 查询性能过低

# 总体架构总结（一句话版）

本次改造本质是：

从 “同步 \+ 文本 memory SDK” 升级为 “异步 \+ 结构化 fact \+ metadata 索引 \+ 高性能 PGVector memory service”

# 核心变化（3点压缩版）

1. Memory 结构化
        

    - fact index

    - metadata binding

    - strict update prompt

2. 架构异步化
        

    - async pipeline

    - parallel embedding

    - async APIs

3. 存储生产化
        

    - PGVector \+ GIN \+ BTree

    - PostgreSQL tuning

    - JSONB indexing
