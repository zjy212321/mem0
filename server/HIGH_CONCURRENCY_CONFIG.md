# Mem0 高并发配置指南 (200并发)

## 当前配置架构

### 1. 应用层配置
```yaml
# docker-compose.yaml
command: uvicorn main:app --host 0.0.0.0 --port 8000 --workers 16 --loop uvloop --http httptools
```

**配置说明：**
- `--workers 16`: 16个工作进程
- `--loop uvloop`: 使用uvloop替代默认asyncio（性能提升2-3倍）
- `--http httptools`: 使用httptools解析HTTP（更快）

### 2. 数据库连接池配置
```python
# main.py
"minconn": 10,  # 每个worker最小10个连接
"maxconn": 12,  # 每个worker最大12个连接
```

**连接数计算：**
```
总连接数 = 16 workers × 12 maxconn = 192 个连接
PostgreSQL限制 = 200 个连接
安全缓冲 = 8 个连接（用于管理、监控等）
```

### 3. PostgreSQL配置
```yaml
-c max_connections=200
-c shared_buffers=120GB
-c work_mem=64MB
-c max_worker_processes=128
-c max_parallel_workers=64
```

## 并发能力评估

### 理论并发容量
```
同步端点 (/memories, /search): 
  16 workers = 16个并发请求

异步端点 (/memories_async, /search_async): 
  16 workers × 异步IO = 数百个并发IO操作
```

### 实际瓶颈分析

**请求处理时间分布（估算）：**
```
LLM API调用 (qwen3.5-flash):    500-2000ms  (60-70%)
Embedding API调用:               100-500ms   (20-30%)
数据库操作:                       10-50ms    (5-10%)
应用逻辑:                         5-20ms     (2-5%)
```

**200并发的实际含义：**
- 如果平均响应时间 = 1000ms
- 16个worker每秒处理 = 16个请求
- 200个并发请求会导致排队等待
- 实际QPS ≈ 16 req/s

## 优化建议

### 1. 立即可用（已配置）
✅ 16 workers + uvloop + httptools
✅ 优化的数据库连接池 (192 connections)
✅ 使用异步端点 `/memories_async` 和 `/search_async`

### 2. 外部服务优化（关键）

#### LLM服务优化
```python
# 建议配置：
- 增加LLM API的并发限制
- 使用本地部署的LLM（减少网络延迟）
- 实现请求批处理
- 添加LLM响应缓存
```

#### Embedding服务优化
```python
# 当前: http://183.147.142.103:8091/v1/
# 建议：
- 确认该服务支持200+并发
- 考虑本地部署embedding模型
- 实现embedding缓存（相同文本不重复计算）
```

### 3. 代码层优化

#### 使用异步端点
```bash
# ❌ 同步端点（阻塞）
POST /memories
POST /search

# ✅ 异步端点（非阻塞）
POST /memories_async
POST /search_async
```

#### 添加超时配置
```python
# 在 LLM 和 Embedding 调用中添加超时
"llm": {
    "config": {
        "timeout": 30,  # 30秒超时
        "max_retries": 3
    }
}
```

### 4. 监控与调优

#### 监控指标
```bash
# 1. 监控数据库连接
watch -n 2 "docker exec mem0-dev-postgres-1 psql -U postgres -c 'SELECT count(*) FROM pg_stat_activity;'"

# 2. 监控worker状态
docker stats mem0-dev-mem0-1

# 3. 监控响应时间
# 在日志中查看请求处理时间
```

#### 性能测试
```bash
# 使用wrk进行压测
wrk -t20 -c200 -d60s http://localhost:8890/search_async \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your_api_key" \
  -d '{"query":"test","user_id":"test_user"}'
```

### 5. 水平扩展方案

如果单台机器无法满足200并发：

#### 方案A: 多容器负载均衡
```yaml
# docker-compose.yaml
services:
  mem0-1:
    build: ...
    ports:
      - "8891:8000"
    command: uvicorn main:app --host 0.0.0.0 --port 8000 --workers 8
  
  mem0-2:
    build: ...
    ports:
      - "8892:8000"
    command: uvicorn main:app --host 0.0.0.0 --port 8000 --workers 8
  
  nginx:
    image: nginx:alpine
    ports:
      - "8890:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
```

#### 方案B: 使用Kubernetes
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mem0
spec:
  replicas: 4  # 4个pod
  template:
    spec:
      containers:
      - name: mem0
        command: ["uvicorn", "main:app", "--workers", "4"]
```

## 常见问题排查

### 1. 数据库连接耗尽
```
错误: "sorry, too many clients already"
解决: 
- 减少 maxconn 或 workers
- 检查连接泄漏
- 重启服务清理连接
```

### 2. 内存不足
```
错误: OOM Killer
解决:
- 减少 workers 数量
- 增加服务器内存
- 优化模型加载
```

### 3. LLM/Embedding超时
```
错误: TimeoutError
解决:
- 增加超时时间
- 实现重试机制
- 优化外部服务性能
```

## 配置检查清单

- [ ] 16 workers 已配置
- [ ] uvloop 和 httptools 已启用
- [ ] 数据库连接池: 192 connections
- [ ] PostgreSQL max_connections: 200
- [ ] 使用异步端点 `/memories_async` 和 `/search_async`
- [ ] 外部LLM服务支持高并发
- [ ] 外部Embedding服务支持高并发
- [ ] 已配置超时和重试机制
- [ ] 监控系统已部署
- [ ] 已进行压力测试

## 预期性能

基于当前配置：
```
并发端点 (/memories_async, /search_async):
  - 理论QPS: 50-200 req/s (取决于外部API响应时间)
  - 并发连接: 200+
  - 响应时间: 500-3000ms (主要由LLM决定)

同步端点 (/memories, /search):
  - 理论QPS: 10-20 req/s
  - 并发请求: 16 (受worker数量限制)
```

**关键提示**: 真正的瓶颈在外部LLM和Embedding服务，不在Mem0应用本身。
