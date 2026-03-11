# 存储芯片知识库AI (Lite)

简化版存储芯片知识库AI系统，使用 **Claude API** 作为LLM、**本地 sentence-transformers** 做向量化、**阿里云 OSS V2 向量索引** 作为云向量库。

## 架构

```
用户 → FastAPI → Agent (Claude Tool Use) → 料号解析工具
                → RAG (本地向量化 → 阿里云ANN搜索 → Claude生成)
                → 文档上传 (分块 → 嵌入 → 阿里云存储)
```

| 组件 | 技术选型 |
|------|----------|
| LLM | Claude API (anthropic SDK) |
| Embedding | sentence-transformers `all-MiniLM-L6-v2` (384维，本地运行) |
| 向量库 | 阿里云 OSS V2 Vector Index (云端) |
| 文档加载 | LangChain Community (PDF/TXT/CSV/MD) |
| Web框架 | FastAPI + Uvicorn |
| 前端 | 单页 HTML (无框架) |

## 快速开始

### 1. 安装依赖

```bash
cd knowledge_ai_lite
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 填写以下必要配置:
#   ANTHROPIC_API_KEY    – Claude API 密钥
#   ALIYUN_ACCESS_KEY    – 阿里云 Access Key
#   ALIYUN_SECRET_KEY    – 阿里云 Secret Key
#   ALIYUN_OSS_ENDPOINT  – OSS 域名
#   ALIYUN_OSS_BUCKET    – Bucket 名称
```

### 3. 启动服务

```bash
python main.py
```

服务启动后访问 http://localhost:8000 即可打开 Web 界面。

## API 端点

### 健康检查
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/health` | 基础健康检查 |
| GET | `/api/v1/health/status` | 详细状态 |

### 料号解析 (Agent)
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/agent/parse_json` | 解析单条料号 (JSON) |
| POST | `/api/v1/agent/calculate_json` | 解析并计算参数 |
| POST | `/api/v1/agent/compare_json` | 多料号对比 |
| POST | `/api/v1/agent/bom_json` | 生成 BOM 清单 |
| POST | `/api/v1/agent/chat` | Claude Agent 聊天 |

### 知识库 (RAG)
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/query` | RAG 问答 |
| POST | `/api/v1/stream` | 流式问答 (SSE) |
| POST | `/api/v1/retrieve` | 仅检索 |

### 文档管理
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/documents/upload` | 上传文档 |
| POST | `/api/v1/documents/index_dir` | 索引目录 |
| GET  | `/api/v1/documents/stats` | 向量库统计 |

## 项目结构

```
knowledge_ai_lite/
├── main.py                  # 入口
├── requirements.txt
├── .env.example
├── app/
│   ├── main.py              # FastAPI 工厂
│   ├── config.py            # 配置 (Pydantic Settings)
│   ├── agent/
│   │   ├── agent.py         # Claude Tool Use Agent
│   │   ├── part_number_parser.py  # 料号解析核心
│   │   └── tools.py         # 工具函数
│   ├── rag/
│   │   └── chain.py         # RAG Chain (Claude API)
│   ├── embeddings/
│   │   └── local_embedding.py  # 本地向量化
│   ├── vectorstore/
│   │   └── aliyun_store.py  # 阿里云向量库
│   ├── retriever/
│   │   └── vector_retriever.py  # 检索器
│   ├── loader/
│   │   └── document_loader.py   # 文档加载
│   ├── api/                 # API 路由
│   │   ├── health.py
│   │   ├── documents.py
│   │   ├── rag.py
│   │   └── agent.py
│   └── static/
│       └── index.html       # 前端页面
└── data/                    # 文档存放目录
```

## 与完整版的区别

| 特性 | 完整版 (knowledge_ai) | 精简版 (knowledge_ai_lite) |
|------|----------------------|---------------------------|
| LLM | Ollama / OpenAI | Claude API |
| Embedding | Ollama / OpenAI | 本地 sentence-transformers |
| 向量库 | Milvus + 阿里云 | 仅阿里云 OSS V2 |
| 文档处理 | 多策略分块、表格提取、图片OCR | 基础分块 (RecursiveCharacterTextSplitter) |
| Agent | 规则路由 | Claude Tool Use |
| 数据库 | PostgreSQL (SQLAlchemy) | 无 (无状态) |
| 代码量 | ~5000+ 行 | ~2000 行 |
