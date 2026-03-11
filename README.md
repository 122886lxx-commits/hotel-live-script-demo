# hotel-live-script-demo

一个面向直播场景的可演示 MVP，包含两个并列功能：

1. 直播话术生成（酒店口播）
2. 直播问答生成（销售型答疑）

系统统一采用：**规则骨架 + API 改写 + 模板保底**。  
目标是保证“可运行、可演示、可解释”，即使没配置 API 也能稳定输出。

## 功能定位

### 直播话术
- 输入酒店名称和输出控制项
- 输出一段结构化的直播口播话术

### 直播问答
- 输入直播间问题（如“这家离外滩近吗？”）
- 输出一段“先解惑，再种草，再轻转化”的直播回答
- 不是通用聊天机器人，不是百科问答，不是客服 FAQ

## 为什么不是通用聊天机器人

- 产品目标是直播间转化答疑，而不是开放域闲聊。
- 回答必须围绕“已知酒店素材”展开，避免编造事实。
- 问题先路由到类型（location/price_value/rights/...），再按对应结构生成答案。

## 三层结构

### A. 直播话术
- 内容配置层（content config）
- 话术规划层（script planner）
- 风格 skill 层（style skill）

### B. 直播问答
- 问题配置层（question config）
- 问答规划层（qa planner）
- 风格 skill 层（style skill for live Q&A）

## 统一生成策略

调用顺序：

1. 规则骨架（planner）先产结构
2. 若有 API key：尝试 LLM 改写
3. 若无 key 或 API 异常：自动模板保底

页面会显示当前输出通道：
- `LLM 改写`
- `模板保底（未配置API）`
- `模板保底（LLM失败自动降级）`

## 当前支持的问题类型（直播问答）

- `location`
- `room`
- `price_value`
- `rights`
- `stock_urgency`
- `audience_fit`
- `compare`
- `trust_risk`
- `travel_scenario`
- `brand_quality`
- `generic_consult`（兜底）

## 项目目录

```text
hotel-live-script-demo/
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── data/
│   ├── hotels.json
│   ├── content_config_example.yaml
│   ├── style_skill_daerge.yaml
│   ├── qa_examples.yaml
│   └── style_skill_daerge_qa.yaml
├── core/
│   ├── matcher.py
│   ├── planner.py
│   ├── template_fallback.py
│   ├── llm_generator.py
│   ├── prompt_builder.py
│   ├── pipeline.py
│   ├── schemas.py
│   ├── question_router.py
│   ├── qa_planner.py
│   ├── qa_template_fallback.py
│   ├── qa_prompt_builder.py
│   ├── qa_pipeline.py
│   └── knowledge_helpers.py
└── utils/
    ├── config.py
    └── io.py
```

## 安装与启动

```bash
cd /Users/a1/Downloads/杂/直播话术/hotel-live-script-demo
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## 环境变量

```bash
cp .env.example .env
```

`.env`：

```env
OPENAI_API_KEY=
OPENAI_BASE_URL=
OPENAI_MODEL=gpt-4.1-mini
```

不配置也能跑，默认模板保底输出。

## 后续扩展方向

1. 接入真实酒店数据库和库存接口
2. 引入点评摘要，增强 trust_risk 类型回答
3. 支持更多主播风格 skill（多 YAML）
4. 支持更多渠道输出（短视频脚本、私信回复）
