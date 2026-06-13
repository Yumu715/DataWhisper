"""
分析报告生成模块
自动生成 Markdown 格式的数据分析报告
"""

import pandas as pd
from datetime import datetime
from typing import Optional, List, Dict, Any


class Reporter:
    """报告生成器：自动创建结构化的数据分析报告"""

    @staticmethod
    def generate_report(
        df: pd.DataFrame,
        df_meta: dict,
        analysis_history: List[Dict[str, Any]],
        filename: str = "",
    ) -> str:
        """
        生成完整的 Markdown 分析报告
        """
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        lines = [
            f"# 📊 DataWhisper 数据分析报告",
            f"",
            f"**生成时间**: {now}  ",
        ]
        if filename:
            lines.append(f"**数据文件**: {filename}  ")

        lines.extend(
            [
                f"**数据规模**: {df_meta['shape'][0]} 行 × {df_meta['shape'][1]} 列  ",
                f"**内存占用**: {df_meta.get('memory_usage', 'N/A')}  ",
                "",
                "---",
                "",
                "## 📋 数据概览",
                "",
            ]
        )

        # 列信息表
        lines.append("| 列名 | 数据类型 | 缺失数 | 缺失率 |")
        lines.append("|------|----------|--------|--------|")
        for col in df_meta["columns"]:
            dtype = df_meta["dtypes"].get(col, "unknown")
            missing = df_meta["missing_count"].get(col, 0)
            missing_pct = df_meta["missing_pct"].get(col, 0)
            lines.append(f"| {col} | {dtype} | {missing} | {missing_pct:.1f}% |")

        lines.extend(["", "## 📈 数据统计摘要", ""])

        # 数值列统计
        numeric_df = df.describe()
        if not numeric_df.empty:
            lines.append("```")
            lines.append(numeric_df.to_string())
            lines.append("```")

        # 分析历史
        if analysis_history:
            lines.extend(["", "---", "", "## 💬 分析对话记录", ""])
            for i, item in enumerate(analysis_history[-10:], 1):  # 最近10条
                lines.append(f"### Q{i}: {item.get('query', '')}")
                lines.append(f"**分析意图**: {item.get('intent', 'N/A')}  ")
                lines.append(f"**图表类型**: {item.get('chart_type', 'N/A')}  ")
                if item.get("insight"):
                    lines.append(f"**洞察**: {item['insight']}")
                lines.append("")

        lines.extend(
            [
                "---",
                "",
                f"*报告由 [DataWhisper](https://github.com/yourusername/DataWhisper) 自动生成*",
            ]
        )

        return "\n".join(lines)

    @staticmethod
    def export_report(report_text: str, filepath: str):
        """将报告导出为文件"""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(report_text)
