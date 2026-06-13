"""
LLM 智能分析引擎
将用户的自然语言问题转化为数据分析操作
"""

import json
import os
import re
from typing import Optional, Dict, Any
from dotenv import load_dotenv

load_dotenv()


class LLMEngine:
    """LLM 分析引擎：理解自然语言并生成分析方案"""

    def __init__(self):
        self.api_key = os.getenv("LLM_API_KEY", "")
        self.base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
        self.model = os.getenv("LLM_MODEL", "gpt-4o-mini")
        self.client = None

    def _ensure_client(self):
        """延迟初始化 OpenAI 客户端"""
        if self.client is None:
            try:
                from openai import OpenAI

                self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
            except ImportError:
                raise ImportError("请安装 openai 库: pip install openai")

    @property
    def is_configured(self) -> bool:
        """检查 API 是否已配置"""
        return bool(self.api_key and self.api_key != "your-api-key-here")

    def _build_data_context(self, df_meta: dict) -> str:
        """构建数据上下文信息供 LLM 理解"""
        lines = [
            f"数据集形状: {df_meta['shape'][0]} 行 × {df_meta['shape'][1]} 列",
            f"列名列表: {', '.join(df_meta['columns'])}",
            f"数值列: {', '.join(df_meta.get('numeric_columns', []))}",
            f"类别列: {', '.join(df_meta.get('categorical_columns', []))}",
            "",
            "各列数据类型:",
        ]
        for col, dtype in df_meta.get("dtypes", {}).items():
            lines.append(f"  - {col}: {dtype}")
        return "\n".join(lines)

    def analyze_query(self, query: str, df_meta: dict) -> Dict[str, Any]:
        """
        分析用户查询，返回结构化的分析方案
        """
        if not self.is_configured:
            # 没有配置 API Key，使用规则引擎降级
            return self._rule_based_analysis(query, df_meta)

        self._ensure_client()

        data_context = self._build_data_context(df_meta)
        numeric_cols = df_meta.get("numeric_columns", [])
        categorical_cols = df_meta.get("categorical_columns", [])

        system_prompt = f"""你是一个数据分析专家。根据用户的问题和数据集信息，生成一个 JSON 格式的分析方案。

当前数据集信息:
{data_context}

请返回严格 JSON 格式（不要包含 markdown 代码块标记）:
{{
    "intent": "用户意图: describe/trend/correlation/distribution/compare/anomaly/aggregate/unknown",
    "chart_type": "推荐图表: line/bar/scatter/pie/heatmap/histogram/box/table/none",
    "x_column": "X轴列名或null",
    "y_column": "Y轴列名或null", 
    "group_column": "分组列名或null",
    "operation": "操作: mean/sum/count/std/describe/null",
    "title": "图表标题",
    "explanation": "对用户问题的理解和分析思路说明(中文)"
}}"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": query},
                ],
                temperature=0.1,
                max_tokens=500,
            )

            content = response.choices[0].message.content.strip()
            # 尝试提取 JSON（处理可能包含 markdown 代码块的情况）
            json_match = re.search(r"\{.*\}", content, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                result["_raw_response"] = content
                return result

        except Exception as e:
            print(f"LLM 调用失败: {e}")

        # 降级到规则引擎
        return self._rule_based_analysis(query, df_meta)

    def generate_insight(self, query: str, df_meta: dict, analysis_result: dict) -> str:
        """基于分析结果生成自然语言洞察"""
        if not self.is_configured:
            return self._generate_basic_insight(analysis_result, df_meta)

        self._ensure_client()
        data_context = self._build_data_context(df_meta)

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": f"你是一个数据分析专家。根据分析结果，用中文给出简洁的数据洞察（2-4句话），指出关键发现和趋势。\n\n数据集信息:\n{data_context}",
                    },
                    {
                        "role": "user",
                        "content": f"用户问题: {query}\n分析结果: {json.dumps(analysis_result, ensure_ascii=False)}",
                    },
                ],
                temperature=0.3,
                max_tokens=300,
            )
            return response.choices[0].message.content.strip()
        except Exception:
            return self._generate_basic_insight(analysis_result, df_meta)

    def _rule_based_analysis(self, query: str, df_meta: dict) -> Dict[str, Any]:
        """
        基于规则的降级分析（无需 API Key 时使用）
        通过关键词匹配推断用户意图
        """
        query_lower = query.lower()
        numeric_cols = df_meta.get("numeric_columns", [])
        categorical_cols = df_meta.get("categorical_columns", [])

        # 关键词 → 意图映射
        if any(kw in query_lower for kw in ["趋势", "趋势图", "趋势分析", "trend", "变化", "走向", "时间"]):
            intent = "trend"
            chart_type = "line"
        elif any(kw in query_lower for kw in ["相关", "相关性", "correlation", "关系"]):
            intent = "correlation"
            chart_type = "heatmap"
        elif any(kw in query_lower for kw in ["分布", "分布图", "distribution", "直方图", "histogram"]):
            intent = "distribution"
            chart_type = "histogram"
        elif any(kw in query_lower for kw in ["对比", "比较", "compare", "柱状图", "bar"]):
            intent = "compare"
            chart_type = "bar"
        elif any(kw in query_lower for kw in ["占比", "比例", "饼图", "pie", "份额"]):
            intent = "compare"
            chart_type = "pie"
        elif any(kw in query_lower for kw in ["异常", "异常值", "anomaly", "outlier", "箱线图", "box"]):
            intent = "anomaly"
            chart_type = "box"
        elif any(kw in query_lower for kw in ["概览", "概述", "汇总", "describe", "summary", "摘要", "基本情况"]):
            intent = "describe"
            chart_type = "table"
        elif any(kw in query_lower for kw in ["均值", "平均", "mean", "avg", "总和", "sum", "总计", "aggregate"]):
            intent = "aggregate"
            chart_type = "bar"
        else:
            intent = "describe"
            chart_type = "table"

        # 尝试匹配列名
        x_col = None
        y_col = None
        group_col = None

        all_columns = {col.lower(): col for col in df_meta.get("columns", [])}
        for keyword, col in all_columns.items():
            if keyword in query_lower:
                if col in numeric_cols:
                    y_col = col
                elif col in categorical_cols:
                    x_col = col

        # 自动推断：X 轴优先选类别列或日期列，Y 轴选第一个数值列
        if not x_col and categorical_cols:
            x_col = categorical_cols[0]
        if not y_col and numeric_cols:
            y_col = numeric_cols[0]

        return {
            "intent": intent,
            "chart_type": chart_type,
            "x_column": x_col,
            "y_column": y_col,
            "group_column": group_col,
            "operation": "describe" if intent == "describe" else "mean",
            "title": f"数据分析: {query[:30]}",
            "explanation": f"根据关键词匹配推断为 {intent} 分析",
            "_rule_based": True,
        }

    def _generate_basic_insight(self, analysis_result: dict, df_meta: dict) -> str:
        """生成基本的文字洞察（无需 LLM）"""
        intent = analysis_result.get("intent", "")
        shape = df_meta.get("shape", (0, 0))
        missing = sum(1 for v in df_meta.get("missing_count", {}).values() if v > 0)

        insights = [
            f"📊 数据集共 {shape[0]} 行 {shape[1]} 列。",
            f"🔍 检测到 {missing} 列存在缺失值。",
        ]

        if intent == "trend":
            insights.append("📈 趋势分析: 建议关注数据随时间的变化规律和周期性模式。")
        elif intent == "correlation":
            insights.append("🔗 相关性分析: 热力图展示了各变量之间的线性关系强弱。")
        elif intent == "distribution":
            insights.append("📉 分布分析: 观察数据的集中趋势、离散程度和偏态特征。")
        elif intent == "anomaly":
            insights.append("⚠️ 异常检测: 箱线图展示了数据中的离群点，建议核实异常原因。")

        return "\n".join(insights)
