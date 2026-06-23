# CampusMate 校园生活百事通助手

这是“第二部分：案例A——校园生活百事通助手”的 FastAPI 企业级增强版实训项目。系统围绕校园办事问答构建，支持 RAG 检索、来源追溯、智能体工具调用、多轮对话、知识库管理和质量评估。

## 功能亮点

- 校园生活 RAG 问答：覆盖请假、奖学金、宿舍报修、一卡通、选课退课等场景。
- 可追溯来源：回答展示命中的规则、来源和匹配分。
- 智能体工具：教学周查询、绩点计算、奖学金资格初筛、请假材料清单、宿舍报修模板。
- 多轮会话：按会话保存最近对话上下文。
- 管理后台：查看知识库数量、上传 CSV、刷新知识库、查看问答日志。
- 质量评估：自动运行测试问题并生成 `reports/evaluation_report.json`。
- 离线可演示：没有 API Key 也能基于本地知识库完成检索式回答。
- 大模型增强：配置星火 HTTP APIPassword 后，自动启用星火 X2 生成；未配置时使用本地 RAG 降级回答。
- 校园服务中心：通知公告、失物招领、常用电话、办事模板生成。
- 运营闭环：用户反馈、未命中问题池、管理后台持续优化知识库。

## 项目结构

```text
app/
  main.py                 FastAPI 入口
  routers/                页面和接口路由
  services/               RAG、检索、工具、日志、评估服务
  templates/              HTML 页面
  static/                 CSS 和 JavaScript
data/
  campus_data.csv         校园知识库
  test_questions.csv      评估问题集
logs/                     问答日志
reports/                  评估报告
tests/                    自动测试
```

## 运行步骤

1. 推荐使用 Python 3.10。你的电脑上可以直接使用：

```bash
D:\python\python.exe -m pip install -r requirements.txt
```

2. 可选：配置星火大模型 API。

复制 `.env.example` 为 `.env`，填写：

```text
LLM_PROVIDER=spark
SPARK_API_PASSWORD=你的星火HTTP APIPassword
SPARK_BASE_URL=https://spark-api-open.xf-yun.com/x2/
SPARK_MODEL=spark-x
```

星火 X2 的 HTTP 接口兼容 OpenAI SDK，因此项目直接用 `openai` 包调用。不要把 APPID、APISecret、APIKey 或 APIPassword 写入代码，也不要提交到仓库。

配置完成后，可测试星火 API：

```bash
D:\python\python.exe scripts\test_spark_api.py
```

3. 启动项目：

```bash
D:\python\python.exe run.py
```

也可以双击项目根目录下的 `start.bat` 启动。

4. 浏览器访问：

```text
http://127.0.0.1:8000
```

## 页面说明

- `/`：校园智能问答首页
- `/tools`：校园常用工具
- `/campus`：校园服务中心
- `/knowledge`：知识库检索
- `/evaluation`：问答质量评估
- `/admin`：管理后台

## 知识库 CSV 格式

```text
id,category,question,answer,source,keywords
```

每条数据都应尽量包含明确来源，方便 RAG 回答时给出依据。

## 推荐演示问题

- 我发烧了想请三天病假怎么办？
- 奖学金要求平均绩点多少？
- 宿舍灯坏了怎么报修？
- 一卡通丢了怎么处理？
- 选错课还能退吗？
- 绩点 85,90,78 怎么算？
- 现在是第几周？

## 企业级增强点

本项目没有停留在简单脚本层面，而是采用服务分层、前后端页面分离、日志记录、后台维护、评估报告和可配置大模型接口的结构，适合作为实训答辩展示项目。

## 答辩材料

项目已提供答辩展示指南和架构图：

```text
PRESENTATION_GUIDE.md
```
