Skip to main content

🚀GLM-4.6 代码编程专享计划 • 限时优惠 Coding Plan ➞

智谱AI开放文档 home pagelight logo

Search...
⌘K
控制台
财务
API Key
个人中心

使用指南
API 文档
场景示例
编码套餐
更新日志
上新活动
条款与协议
常见问题
API 指引
使用概述
错误码
速率限制
模型 API
POST
对话补全
POST
对话补全(异步)
POST
生成视频(异步)
GET
查询异步结果
POST
图像生成
POST
语音转文本
POST
文本转语音
POST
音色复刻
GET
音色列表
POST
删除音色
POST
文本嵌入
POST
文本重排序
POST
文本分词器
工具 API
POST
网络搜索
POST
网页阅读
POST
内容安全
POST
文件解析(同步)
POST
文件解析
GET
解析结果
POST
OCR 服务
Agent API
POST
智能体对话
POST
异步结果
POST
对话历史
文件 API
GET
文件列表
POST
上传文件
DEL
删除文件
GET
文件内容
批处理 API
GET
列出批处理任务
POST
创建批处理任务
GET
检索批处理任务
POST
取消批处理任务
知识库 API
POST
知识库检索
GET
知识库列表
POST
创建知识库
GET
知识库详情
PUT
编辑知识库
DEL
删除知识库
GET
知识库使用量
GET
文档列表
POST
上传文件文档
POST
上传URL文档
POST
解析文档图片
GET
文档详情
DEL
删除文档
POST
重新向量化
实时 API
WSS
音视频通话
助理 API
POST
助手对话
deprecated
POST
助手列表
deprecated
POST
助手会话列表
deprecated
智能体 API（旧）
GET
获取智能体输入参数
deprecated
POST
文件上传
deprecated
POST
获取文件解析状态
deprecated
POST
创建新会话
deprecated
POST
推理接口
deprecated
POST
知识库切片引用位置信息
deprecated
GET
推荐问题接口
deprecated

On this page
API 端点
身份验证
调试工具
调用示例
API 指引
使用概述

Copy page

API 参考文档描述了您可以用来与 智谱AI 开放平台交互的 RESTful API 详情信息，您也可以通过点击 Try it 按钮调试 API。
智谱AI 开放平台提供标准的 HTTP API 接口，支持多种编程语言和开发环境，同时也提供 SDKs 方便开发者调用。
​
API 端点
智谱AI 开放平台的通用 API 端点如下：
https://open.bigmodel.cn/api/paas/v4
注意：使用 GLM 编码套餐 时，需要配置专属的
Coding 端点 - https://open.bigmodel.cn/api/coding/paas/v4
而非通用端点 - https://open.bigmodel.cn/api/paas/v4/
注意：Coding API 端点仅限 Coding 场景，并不适用通用 API 场景，请区分使用。
​
身份验证
开放平台 API 使用标准的 HTTP Bearer 进行身份验证。 认证需要 API 密钥，您可以在 API Keys 页面 创建或管理。
API 密钥应通过 HTTP 请求头中的 HTTP Bearer 身份验证提供。
Authorization: Bearer YOUR_API_KEY
建议将 API Key 设置为环境变量替代硬编码到代码中，以提高安全性。
​
调试工具
在 API 详情页面，右上方有丰富的 调用示例，可以点击切换查看不同场景的示例。
提供 API 调试工具允许开发者快速尝试 API 调用。只需在 API 详情页面点击 Try it 即可开始。
在 API 详情页面，有许多交互选项，有些交互按钮可能不容易发现需要您留意，例如 切换输入类型下拉框、切换标签页 和 添加新内容 等。
您可以点击 Add an item 或 Add new property 来添加 API 需要的更多属性。
注意: 当切换不同标签页后，您需要重新输入或重新切换之前的属性值。
​
调用示例
cURL
Python SDK
Java SDK
Python SDK(旧)
curl -X POST "https://open.bigmodel.cn/api/paas/v4/chat/completions" \
-H "Content-Type: application/json" \
-H "Authorization: Bearer YOUR_API_KEY" \
-d '{
    "model": "glm-4.6",
    "messages": [
        {
            "role": "system",
            "content": "你是一个有用的AI助手。"
        },
        {
            "role": "user",
            "content": "你好，请介绍一下自己。"
        }
    ],
    "temperature": 1.0,
    "stream": true
}'
错误码
Ask a question...

使用概述 - 智谱AI开放文档