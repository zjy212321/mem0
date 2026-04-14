# Mem0 Async API 接口文档

## 基础信息


## 1. 异步创建记忆 (POST /memories_async)

### 接口说明

异步存储新的记忆到 Mem0 系统中。该接口会将用户消息进行分析，提取关键事实（facts），并与现有记忆进行比对，自动执行添加、更新或删除操作。

### 请求信息

- **URL**: `http://183.147.142.103:8890/memories_async` // 算法服务器的测试地址，生产环境待定
- **Method**: `POST`
- **Content-Type**: `application/json`
- **认证**: 需要 API Key 默认：patchx

### 请求头

```
Content-Type: application/json
X-API-Key: patchx
```

### 请求体

```json
{
  "messages": [
    {
      "role": "string",      // 必填，消息角色："user" 或 "assistant"
      "content": "string"    // 必填，消息内容
    }
  ],
  "user_id": "string",       // 可选，用户ID（至少需要 user_id/agent_id/run_id 之一）
  "agent_id": "string",      // 可选，代理ID
  "run_id": "string",        // 可选，运行ID
  "metadata": {              // 可选，自定义元数据
    "key": "value"
  },
  "infer": true,             // 可选，是否从消息中提取事实，默认 true
  "memory_type": "string",   // 可选，记忆类型（如 "core"）
  "prompt": "string"         // 可选，自定义事实提取提示词
}
```

### 请求示例

```bash
curl -X POST "http://183.147.142.103:8890/memories_async" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: patchx" \
  -d '{
    "messages": [
      {
        "role": "user",
        "content": "I like to play tennis on weekends"
      }
    ],
    "user_id": "user_123",
    "metadata": {
      "category": "hobbies",
      "confidence": 0.9
    }
  }'
```

### 响应

#### 成功响应 (200 OK)

```json
{
  "results": [
    {
      "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "memory": "User likes to play tennis on weekends",
      "event": "ADD",
      "score": null,
      "actor_id": null,
      "role": "user",
      "metadata": {
        "category": "hobbies",
        "confidence": 0.9
      },
      "created_at": "2024-01-15T10:30:00.000000+00:00",
      "updated_at": null
    }
  ],
  "relations": []
}
```

#### 错误响应

**400 Bad Request** - 缺少必需参数
```json
{
  "detail": "At least one identifier (user_id, agent_id, run_id) is required."
}
```

**500 Internal Server Error** - 服务器错误
```json
{
  "detail": "Error message details here"
}
```

### 字段说明

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `messages` | Array[Message] | ✅ | 消息列表，每个消息包含 role 和 content |
| `messages[].role` | String | ✅ | 消息角色："user" 或 "assistant" |
| `messages[].content` | String | ✅ | 消息内容 |
| `user_id` | String | ⚠️ | 用户标识符（与 agent_id/run_id 至少一个） |
| `agent_id` | String | ⚠️ | 代理标识符（与 user_id/run_id 至少一个） |
| `run_id` | String | ⚠️ | 运行标识符（与 user_id/agent_id 至少一个） |
| `metadata` | Object | ❌ | 自定义元数据，会附加到记忆中 |
| `infer` | Boolean | ❌ | 是否进行事实提取，默认 true |
| `memory_type` | String | ❌ | 记忆类型（如 "core"） |
| `prompt` | String | ❌ | 自定义事实提取提示词 |

### 注意事项

1. **必须提供至少一个标识符**：`user_id`、`agent_id` 或 `run_id`
2. **异步处理**：该接口使用异步内存实例，适合高并发场景
3. **自动事实提取**：系统会自动从消息中提取关键事实
4. **智能更新**：新事实会与现有记忆比对，自动决定添加/更新/删除
5. **元数据继承**：传入的 metadata 会附加到所有创建的记忆中

---

## 2. 异步搜索记忆 (POST /search_async)

### 接口说明

基于查询文本异步搜索相关记忆。使用向量相似度匹配，返回与查询最相关的记忆。

### 请求信息

- **URL**: `http://183.147.142.103:8890/search_async`
- **Method**: `POST`
- **Content-Type**: `application/json`
- **认证**: 需要 API Key

### 请求头

```
Content-Type: application/json
X-API-Key: patchx
```

### 请求体

```json
{
  "query": "string",         // 必填，搜索查询文本
  "user_id": "string",       // 可选，用户ID过滤
  "agent_id": "string",      // 可选，代理ID过滤
  "run_id": "string",        // 可选，运行ID过滤
  "filters": {               // 可选，传统过滤器
    "key": "value"
  },
  "metadata_filters": {      // 可选，高级元数据过滤器
    "key": {
      "eq": "value",         // 等于
      "ne": "value",         // 不等于
      "in": ["val1", "val2"], // 在列表中
      "nin": ["val1"],       // 不在列表中
      "gt": 10,              // 大于
      "gte": 10,             // 大于等于
      "lt": 10,              // 小于
      "lte": 10,             // 小于等于
      "contains": "text",    // 包含文本
      "icontains": "text"    // 不区分大小写包含
    }
  },
  "limit": 10,               // 可选，返回结果数量限制
  "threshold": 0.7,          // 可选，最小相似度阈值
  "rerank": true             // 可选，是否启用重排序，默认 true
}
```

### 请求示例

```bash
curl -X POST "http://183.147.142.103:8890/search_async" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: patchx" \
  -d '{
    "query": "What sports does the user like?",
    "user_id": "user_123",
    "limit": 5,
    "threshold": 0.7,
    "metadata_filters": {
      "category": {"eq": "hobbies"}
    }
  }'
```

### 响应

#### 成功响应 (200 OK)

```json
{
  "results": [
    {
      "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "memory": "User likes to play tennis on weekends",
      "score": 0.85,
      "user_id": "user_123",
      "agent_id": null,
      "run_id": null,
      "actor_id": null,
      "role": "user",
      "metadata": {
        "category": "hobbies",
        "confidence": 0.9
      },
      "created_at": "2024-01-15T10:30:00.000000+00:00",
      "updated_at": "2024-01-15T10:30:00.000000+00:00"
    },
    {
      "id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
      "memory": "User enjoys swimming in summer",
      "score": 0.78,
      "user_id": "user_123",
      "metadata": {
        "category": "hobbies"
      },
      "created_at": "2024-01-14T15:20:00.000000+00:00",
      "updated_at": null
    }
  ],
  "relations": []
}
```

#### 错误响应

**500 Internal Server Error** - 服务器错误
```json
{
  "detail": "Error message details here"
}
```

### 字段说明

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `query` | String | ✅ | 搜索查询文本 |
| `user_id` | String | ⚠️ | 用户ID过滤（至少需要一个标识符） |
| `agent_id` | String | ⚠️ | 代理ID过滤（至少需要一个标识符） |
| `run_id` | String | ⚠️ | 运行ID过滤（至少需要一个标识符） |
| `filters` | Object | ❌ | 传统过滤器（精确匹配） |
| `metadata_filters` | Object | ❌ | 高级元数据过滤器（支持操作符） |
| `limit` | Integer | ❌ | 返回结果数量限制，默认 100 |
| `threshold` | Float | ❌ | 最小相似度阈值（0.0-1.0） |
| `rerank` | Boolean | ❌ | 是否启用重排序，默认 true |

### 高级过滤器操作符

| 操作符 | 说明 | 示例 |
|--------|------|------|
| `eq` | 等于 | `{"category": {"eq": "hobbies"}}` |
| `ne` | 不等于 | `{"category": {"ne": "work"}}` |
| `in` | 在列表中 | `{"category": {"in": ["hobbies", "sports"]}}` |
| `nin` | 不在列表中 | `{"category": {"nin": ["work"]}}` |
| `gt` | 大于 | `{"confidence": {"gt": 0.8}}` |
| `gte` | 大于等于 | `{"confidence": {"gte": 0.8}}` |
| `lt` | 小于 | `{"confidence": {"lt": 0.5}}` |
| `lte` | 小于等于 | `{"confidence": {"lte": 0.5}}` |
| `contains` | 包含文本 | `{"content": {"contains": "tennis"}}` |
| `icontains` | 不区分大小写包含 | `{"content": {"icontains": "Tennis"}}` |
| `*` | 通配符（任意值） | `{"category": "*"}` |

### 逻辑操作符

```json
{
  "AND": [
    {"category": {"eq": "hobbies"}},
    {"confidence": {"gte": 0.8}}
  ]
}
```

```json
{
  "OR": [
    {"category": {"eq": "hobbies"}},
    {"category": {"eq": "sports"}}
  ]
}
```

```json
{
  "NOT": [
    {"category": {"eq": "work"}}
  ]
}
```

### 注意事项

1. **必须提供至少一个标识符**：`user_id`、`agent_id` 或 `run_id`
2. **相似度分数**：`score` 字段表示查询与记忆的相似度（0.0-1.0）
3. **阈值过滤**：设置 `threshold` 可以过滤低相似度结果
4. **重排序**：启用 `rerank` 可以提高搜索结果的相关性
5. **异步处理**：使用异步实例，适合高并发场景
6. **元数据过滤**：支持复杂的过滤条件，可以精确控制搜索结果

