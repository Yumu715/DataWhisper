# DataWhisper — AI 数据分析助手

<p align="center">
  <strong>🗣️ 用自然语言与你的数据对话</strong><br>
  <em>上传数据，像聊天一样提问，AI 自动完成分析、可视化与洞察</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python"/>
  <img src="https://img.shields.io/badge/Streamlit-1.28+-red.svg" alt="Streamlit"/>
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License"/>
  <a href="https://github.com/Yumu715/DataWhisper/stargazers"><img src="https://img.shields.io/github/stars/Yumu715/DataWhisper?style=social" alt="Stars"/></a>
  <a href="https://github.com/Yumu715/DataWhisper/network/members"><img src="https://img.shields.io/github/forks/Yumu715/DataWhisper?style=social" alt="Forks"/></a>
</p>

---

## ✨ 功能亮点

- 🗣️ **自然语言交互** — 像聊天一样向数据提问，无需编写任何代码
- 📊 **智能图表生成** — AI 自动选择最佳图表类型，生成 Plotly 交互式可视化
- 🔍 **一键自动分析** — 自动生成数据概览、相关性热力图、异常值检测
- 🧠 **多模型兼容** — 支持 OpenAI / DeepSeek / 智谱GLM / 通义千问 等
- 📁 **多格式上传** — 直接拖入 CSV、Excel、JSON 文件
- 📝 **报告导出** — 一键导出完整 Markdown 数据分析报告
- 🔧 **离线降级模式** — 无 API Key 时自动切换规则引擎，核心功能照常使用

## 🏗️ 技术架构

```
用户自然语言输入
       ↓
  LLM 分析引擎（意图识别 / 列名匹配 / 图表推荐）
       ↓
  Plotly 可视化引擎（折线图 / 柱状图 / 热力图 / 箱线图 / 饼图 / 散点图 / 直方图）
       ↓
  AI 洞察生成 + Markdown 报告导出
```

| 层级 | 技术选型 |
|------|----------|
| 前端框架 | Streamlit |
| AI 引擎 | OpenAI 兼容接口（支持任意大模型） |
| 数据可视化 | Plotly Express（交互式图表） |
| 数据处理 | Pandas + NumPy + Scikit-learn |
| 报告生成 | 原生 Markdown 导出 |

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/Yumu715/DataWhisper.git
cd DataWhisper
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置 API Key（可选，强烈推荐）

```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 LLM API Key
```

支持的模型提供商：
- **OpenAI** — GPT-4o / GPT-4o-mini
- **DeepSeek** — deepseek-chat
- **智谱 AI** — GLM-4-Flash
- **通义千问** — qwen-turbo
- 以及任何兼容 OpenAI 接口的服务

> 💡 不配置 API Key 也可以使用！内置规则引擎会通过关键词匹配推断分析意图，自动生成基础图表和洞察。

### 4. 启动应用

```bash
streamlit run app.py
```

浏览器会自动打开 `http://localhost:8501`，开始使用！

## 🎯 使用示例

启动后在对话框中输入自然语言问题：

| 你的问题 | 自动生成的图表 |
|----------|----------------|
| "展示各区域销售额对比" | 📊 分组柱状图 |
| "销售额的月度变化趋势如何？" | 📈 折线图 |
| "哪些变量相关性最强？" | 🔥 相关性热力图 |
| "数据中有异常值吗？" | 📦 箱线图（标记异常点） |
| "产品A的销量分布" | 📉 直方图 + 密度曲线 |
| "各产品市场份额占比" | 🥧 饼图 |
| "生成一份完整的数据分析报告" | 📝 Markdown 报告导出 |

## 📂 项目结构

```
DataWhisper/
├── app.py                 # Streamlit 主应用入口（聊天式 UI）
├── src/
│   ├── __init__.py
│   ├── data_loader.py     # 数据加载、格式检测、清洗、预览
│   ├── llm_engine.py      # LLM 分析引擎 + 规则引擎降级方案
│   ├── visualizer.py      # 7种 Plotly 图表自动生成器
│   └── reporter.py        # Markdown 分析报告生成与导出
├── data/
│   └── sample_sales.csv   # 示例数据集（含区域、产品、销售数据）
├── requirements.txt       # Python 依赖清单
├── .env.example           # API 配置模板
├── .gitignore
├── LICENSE                # MIT 开源协议
└── README.md              # 项目说明
```

## 🧩 核心模块说明

### DataLoader — 数据加载器
- 自动识别 CSV / Excel / JSON 格式
- 生成数据元信息（列名、类型、缺失率、内存占用）
- 内置数据清洗功能（缺失值填充、行删除）

### LLMEngine — AI 分析引擎
- 调用大模型将自然语言转化为结构化分析方案
- 输出：分析意图 → 推荐图表类型 → 匹配数据列 → 图表标题
- 离线模式：关键词匹配 + 规则推断（无需 API Key 也能工作）

### Visualizer — 可视化引擎
- 支持 7 种图表：折线图、柱状图、散点图、饼图、热力图、直方图、箱线图
- 一键自动 EDA：批量生成缺失值分析、相关性矩阵、分布图等
- 所有图表均为 Plotly 交互式（支持缩放、悬停、导出）

### Reporter — 报告生成器
- 自动汇总数据概览 + 分析历史
- 导出为 Markdown 格式（可直接发布到 GitHub Issues / 文档）

## 🔄 工作流程

1. **上传数据** — 拖拽 CSV / Excel / JSON 文件，或使用内置示例数据
2. **提问** — 输入自然语言问题："各区域销售额对比"
3. **AI 分析** — 理解意图 → 匹配列名 → 选择图表 → 生成可视化
4. **查看结果** — 交互式图表 + AI 数据洞察
5. **导出报告** — 一键下载 Markdown 分析报告

## 🤝 参与贡献

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 发起 Pull Request

## 📄 开源协议

本项目基于 MIT 协议开源，详见 [LICENSE](LICENSE) 文件。

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/Yumu715">Yumu715</a> &nbsp;|&nbsp;
  Powered by Python + Streamlit + AI
</p>
