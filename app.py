"""
DataWhisper - AI 数据分析助手
Streamlit 主应用入口
"""

import streamlit as st
import pandas as pd
import os
from datetime import datetime
from src.data_loader import DataLoader
from src.llm_engine import LLMEngine
from src.visualizer import Visualizer
from src.reporter import Reporter

# ============ 页面配置 ============
st.set_page_config(
    page_title="DataWhisper - AI 数据分析助手",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============ 初始化 Session State ============
if "df" not in st.session_state:
    st.session_state.df = None
if "df_meta" not in st.session_state:
    st.session_state.df_meta = None
if "filename" not in st.session_state:
    st.session_state.filename = ""
if "history" not in st.session_state:
    st.session_state.history = []

# ============ 自定义 CSS ============
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        color: #888;
        font-size: 1rem;
        margin-bottom: 1.5rem;
    }
    .chat-bubble-user {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        padding: 12px 16px;
        border-radius: 16px 16px 4px 16px;
        margin: 8px 0;
        max-width: 85%;
    }
    .chat-bubble-ai {
        background: #f0f2f6;
        padding: 12px 16px;
        border-radius: 16px 16px 16px 4px;
        margin: 8px 0;
        max-width: 85%;
    }
    .insight-box {
        background: #f8f9fa;
        border-left: 4px solid #667eea;
        padding: 12px 16px;
        border-radius: 8px;
        margin: 10px 0;
        font-size: 0.95rem;
    }
    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        text-align: center;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #667eea;
    }
    .metric-label {
        color: #888;
        font-size: 0.85rem;
    }
    .stButton > button {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 8px 20px;
        font-weight: 500;
    }
    .stButton > button:hover {
        opacity: 0.9;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# ============ 侧边栏 ============
with st.sidebar:
    st.markdown("## ⚙️ 设置")

    # API 配置状态
    llm = LLMEngine()
    if llm.is_configured:
        st.success(f"✅ AI 已连接 ({llm.model})")
    else:
        st.warning("⚠️ 未配置 LLM API Key")
        with st.expander("🔑 配置 API Key"):
            st.markdown("""
            在项目根目录创建 `.env` 文件：
            ```
            LLM_API_KEY=your-key
            LLM_BASE_URL=https://api.openai.com/v1
            LLM_MODEL=gpt-4o-mini
            ```
            
            支持兼容 OpenAI 接口的模型：
            - OpenAI / DeepSeek / 智谱 / 通义千问
            """)

    # 数据上传
    st.markdown("---")
    st.markdown("### 📁 上传数据")
    uploaded_file = st.file_uploader(
        "选择 CSV / Excel / JSON 文件",
        type=["csv", "xlsx", "xls", "json"],
        help="支持 CSV、Excel、JSON 格式",
    )

    if uploaded_file is not None:
        try:
            df, meta = DataLoader.load_data(uploaded_file, uploaded_file.name)
            st.session_state.df = df
            st.session_state.df_meta = meta
            st.session_state.filename = uploaded_file.name
            st.session_state.history = []
            st.success(f"✅ 已加载: {uploaded_file.name}")
        except Exception as e:
            st.error(f"❌ 加载失败: {str(e)}")

    # 示例数据
    st.markdown("---")
    st.markdown("### 🎲 或使用示例数据")
    sample_option = st.selectbox(
        "选择示例数据集",
        ["不使用", "销售数据 (Sales)", "鸢尾花 (Iris)"],
    )

    if sample_option != "不使用" and st.button("📥 加载示例数据"):
        if sample_option == "销售数据 (Sales)":
            df = _load_sample_sales()
            st.session_state.filename = "sample_sales.csv"
        elif sample_option == "鸢尾花 (Iris)":
            from sklearn.datasets import load_iris
            iris = load_iris()
            df = pd.DataFrame(iris.data, columns=iris.feature_names)
            df["species"] = pd.Categorical.from_codes(iris.target, iris.target_names)
            st.session_state.filename = "iris.csv"

        st.session_state.df = df
        st.session_state.df_meta = DataLoader.get_meta_info(df)
        st.session_state.history = []
        st.rerun()

    # 一键 EDA
    if st.session_state.df is not None:
        st.markdown("---")
        if st.button("🔍 一键自动分析", use_container_width=True):
            st.session_state.run_auto_eda = True
            st.rerun()

    # 底部信息
    st.markdown("---")
    st.markdown(
        "<div style='text-align:center; color:#aaa; font-size:0.8rem;'>"
        "DataWhisper v1.0.0<br>"
        "Made with ❤️ + Streamlit + AI"
        "</div>",
        unsafe_allow_html=True,
    )


def _load_sample_sales() -> pd.DataFrame:
    """生成示例销售数据"""
    import numpy as np

    np.random.seed(42)
    dates = pd.date_range("2024-01-01", periods=180, freq="D")
    regions = ["华东", "华南", "华北", "华中", "西南", "西北"]
    products = ["产品A", "产品B", "产品C", "产品D"]

    data = []
    for date in dates:
        for region in regions:
            for product in products:
                base_sales = np.random.randint(5000, 50000)
                seasonal = np.sin(date.month / 12 * 2 * np.pi) * 5000
                region_factor = {"华东": 1.2, "华南": 1.1, "华北": 1.0, "华中": 0.9, "西南": 0.8, "西北": 0.7}
                sales = int(base_sales * region_factor[region] + seasonal)
                data.append(
                    {
                        "日期": date,
                        "区域": region,
                        "产品": product,
                        "销售额": sales,
                        "订单数": np.random.randint(10, 200),
                        "客户满意度": round(np.random.uniform(3.0, 5.0), 1),
                    }
                )

    return pd.DataFrame(data)


# ============ 主界面 ============

# 标题区域
st.markdown('<div class="main-header">📊 DataWhisper</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-header">AI 数据分析助手 — 用自然语言与你的数据对话</div>',
    unsafe_allow_html=True,
)

# 数据概览仪表盘
if st.session_state.df is not None:
    df = st.session_state.df
    meta = st.session_state.df_meta

    # 关键指标卡片
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(
            f"""<div class="metric-card">
            <div class="metric-value">{meta['shape'][0]:,}</div>
            <div class="metric-label">📊 数据行数</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f"""<div class="metric-card">
            <div class="metric-value">{meta['shape'][1]}</div>
            <div class="metric-label">📋 列数</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            f"""<div class="metric-card">
            <div class="metric-value">{len(meta['numeric_columns'])}</div>
            <div class="metric-label">🔢 数值列</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with col4:
        missing_cols = sum(1 for v in meta["missing_count"].values() if v > 0)
        st.markdown(
            f"""<div class="metric-card">
            <div class="metric-value">{missing_cols}</div>
            <div class="metric-label">⚠️ 含缺失值列</div>
            </div>""",
            unsafe_allow_html=True,
        )

    # 数据预览
    with st.expander("📋 数据预览（前10行）", expanded=False):
        st.dataframe(DataLoader.get_preview(df, 10), use_container_width=True)

    with st.expander("📈 统计摘要", expanded=False):
        st.dataframe(DataLoader.get_describe(df), use_container_width=True)

    # 自动 EDA
    if st.session_state.get("run_auto_eda"):
        st.session_state.run_auto_eda = False
        st.markdown("---")
        st.markdown("## 🔍 自动探索性分析")
        with st.spinner("正在生成分析图表..."):
            charts = Visualizer.create_auto_eda_charts(df)
            if charts:
                cols = st.columns(min(2, len(charts)))
                for i, (name, fig) in enumerate(charts):
                    with cols[i % 2]:
                        st.plotly_chart(fig, use_container_width=True, key=f"auto_eda_{i}")
            else:
                st.info("当前数据集暂无合适的自动分析图表")

    # 对话分析区域
    st.markdown("---")
    st.markdown("## 💬 数据对话")

    # 显示历史对话
    for i, item in enumerate(st.session_state.history):
        # 用户问题
        st.markdown(
            f'<div class="chat-bubble-user">🗣️ {item["query"]}</div>',
            unsafe_allow_html=True,
        )

        # AI 响应
        if item.get("chart"):
            st.plotly_chart(item["chart"], use_container_width=True, key=f"chart_{i}")
        if item.get("insight"):
            st.markdown(
                f'<div class="insight-box">💡 {item["insight"]}</div>',
                unsafe_allow_html=True,
            )

    # 输入框
    st.markdown("---")
    query = st.chat_input("💬 向你的数据提问，例如：'展示各区域销售额对比'")

    if query:
        if not llm.is_configured:
            st.warning("⚠️ 未配置 LLM API Key，使用规则引擎模式（功能有限）。请在 `.env` 文件中配置 API Key 以获得最佳体验。")

        with st.spinner("🤔 AI 正在分析你的问题..."):
            # 1. LLM 分析查询
            analysis = llm.analyze_query(query, meta)

            # 2. 生成图表
            chart_type = analysis.get("chart_type", "bar")
            x_col = analysis.get("x_column")
            y_col = analysis.get("y_column")
            group_col = analysis.get("group_column")
            title = analysis.get("title", query)

            fig = Visualizer.create_chart(
                df=df,
                chart_type=chart_type,
                x_column=x_col,
                y_column=y_col,
                group_column=group_col,
                title=title,
            )

            # 3. 生成洞察
            insight = llm.generate_insight(query, meta, analysis)

            # 4. 保存到历史
            history_item = {
                "query": query,
                "intent": analysis.get("intent", ""),
                "chart_type": chart_type,
                "chart": fig,
                "insight": insight,
                "time": datetime.now().strftime("%H:%M:%S"),
            }
            st.session_state.history.append(history_item)

            # 5. 展示结果
            st.markdown(
                f'<div class="chat-bubble-user">🗣️ {query}</div>',
                unsafe_allow_html=True,
            )
            if fig:
                st.plotly_chart(fig, use_container_width=True, key=f"chart_{len(st.session_state.history)}")
            st.markdown(
                f'<div class="insight-box">💡 {insight}</div>',
                unsafe_allow_html=True,
            )

            # 展示分析细节
            with st.expander("🔧 分析详情"):
                st.json(analysis)

    # 导出报告按钮
    if st.session_state.history:
        st.markdown("---")
        col_btn1, col_btn2 = st.columns([1, 5])
        with col_btn1:
            if st.button("📝 生成分析报告"):
                report = Reporter.generate_report(
                    df, meta, st.session_state.history, st.session_state.filename
                )
                st.download_button(
                    label="📥 下载报告 (Markdown)",
                    data=report,
                    file_name=f"datawhisper_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                    mime="text/markdown",
                )
        with col_btn2:
            if st.button("🗑️ 清除对话历史"):
                st.session_state.history = []
                st.rerun()

else:
    # 空状态 — 引导页
    st.markdown("<br>", unsafe_allow_html=True)
    col_center = st.columns([1, 2, 1])
    with col_center[1]:
        st.markdown("""
        <div style="text-align:center; padding:40px 20px;">
            <div style="font-size:4rem;">📊</div>
            <h3 style="color:#555;">欢迎使用 DataWhisper</h3>
            <p style="color:#888; font-size:1rem;">
                上传数据文件，然后像聊天一样<br>
                用自然语言探索你的数据
            </p>
            <div style="background:#f8f9fa; border-radius:12px; padding:20px; margin:20px 0;">
                <p style="color:#666; font-size:0.9rem; margin:0;">
                    💡 <b>试试这样问：</b><br><br>
                    • "展示各区域销售额对比"<br>
                    • "销售额的月度趋势如何？"<br>
                    • "哪些变量相关性最强？"<br>
                    • "数据中有异常值吗？"<br>
                    • "生成数据概览报告"
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)

# ============ 页脚 ============
st.markdown("---")
st.markdown(
    "<div style='text-align:center; color:#ccc; font-size:0.75rem;'>"
    "DataWhisper v1.0.0 | AI-Powered Data Analysis Assistant | "
    "<a href='https://github.com/yourusername/DataWhisper' style='color:#667eea;'>GitHub</a>"
    "</div>",
    unsafe_allow_html=True,
)
