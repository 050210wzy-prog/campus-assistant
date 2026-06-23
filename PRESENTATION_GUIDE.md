# CampusMate 答辩展示指南

## 一、项目定位

CampusMate 是一个面向校园事务的智能服务大厅，融合 FastAPI Web 应用、校园知识库 RAG、讯飞星火 X2 大模型、办事工具、反馈日志和管理后台。

## 二、系统架构

```mermaid
flowchart LR
    U["学生/管理员"] --> UI["FastAPI + Jinja2 页面"]
    UI --> Chat["Chat API"]
    UI --> Tools["校园工具 API"]
    UI --> Campus["校园服务中心"]
    UI --> Admin["管理后台"]
    Chat --> Intent["意图识别"]
    Intent --> Retriever["校园知识库检索"]
    Retriever --> Data["campus_data.csv"]
    Intent --> Spark["讯飞星火 X2"]
    Chat --> Memory["多轮会话记忆"]
    Chat --> Log["问答日志"]
    UI --> Feedback["回答反馈"]
    Feedback --> FLog["反馈日志"]
    Admin --> Eval["质量评估"]
    Campus --> Notice["通知公告/失物招领/常用电话"]
    Eval --> Report["evaluation_report.json"]
```

## 三、核心创新点

- 校园智能服务大厅：不是单一聊天框，而是服务驾驶舱、聊天 Copilot、流程卡片、推荐问题和服务入口组合。
- 双通道回答：校园规则命中时使用 RAG，未命中时调用星火 X2 做通用回答。
- 可追溯依据：展示回答来源、模型/引擎、置信度和命中资料。
- 智能工具：教学周、绩点、奖学金初筛、请假材料、宿舍报修模板。
- 运营能力：管理后台登录保护、知识库维护、问答日志、用户反馈。
- 校园服务中心：通知公告、失物招领、常用电话、办事模板生成、未命中问题池。
- 质量评估：内置测试集并输出通过率。

## 四、推荐演示流程

1. 打开首页，展示“校园智能服务大厅”。
2. 点击“病假流程”，展示 RAG 回答、来源、流程卡片。
3. 提问“介绍下安徽交通职业技术学院”，展示星火 X2 通用回答。
4. 提问“你接入了什么模型”，展示模型配置。
5. 点击“有帮助/没帮助”，展示反馈能力。
6. 进入 `/campus`，展示通知、失物招领、常用电话和模板生成。
7. 进入 `/admin/login`，使用管理员账号登录。
8. 展示知识库数量、问答日志、用户反馈和未命中问题池。
9. 进入 `/evaluation`，运行质量评估。

## 五、管理员账号

默认配置见 `.env`：

```text
ADMIN_USERNAME=admin
ADMIN_PASSWORD=campusmate123
```

正式部署时请修改默认密码。

## 六、建议截图

- 首页服务大厅
- RAG 问答带来源
- 星火 X2 通用回答
- 回答反馈按钮
- 管理后台登录页
- 管理后台日志与反馈
- 质量评估结果

## 七、运行命令

```powershell
$env:HTTP_PROXY="http://127.0.0.1:7897"
$env:HTTPS_PROXY="http://127.0.0.1:7897"
D:\python\python.exe run.py
```

浏览器访问：

```text
http://127.0.0.1:8000
```
