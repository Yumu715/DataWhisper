"""
数据加载与预处理模块
支持 CSV、Excel、JSON 格式的数据导入
"""

import pandas as pd
import io
from typing import Tuple, Optional


class DataLoader:
    """数据加载器，负责读取和预处理各种格式的数据文件"""

    SUPPORTED_FORMATS = ["csv", "xlsx", "xls", "json"]

    @staticmethod
    def detect_format(filename: str) -> str:
        """根据文件名检测格式"""
        ext = filename.rsplit(".", 1)[-1].lower()
        if ext not in DataLoader.SUPPORTED_FORMATS:
            raise ValueError(f"不支持的文件格式: .{ext}，支持: {DataLoader.SUPPORTED_FORMATS}")
        return ext

    @staticmethod
    def load_data(file_obj, filename: str) -> Tuple[pd.DataFrame, dict]:
        """
        加载数据文件，返回 DataFrame 和元信息
        """
        file_format = DataLoader.detect_format(filename)

        if file_format == "csv":
            df = pd.read_csv(file_obj)
        elif file_format in ("xlsx", "xls"):
            df = pd.read_excel(file_obj)
        elif file_format == "json":
            df = pd.read_json(file_obj)
        else:
            raise ValueError(f"不支持的文件格式: {file_format}")

        meta = DataLoader.get_meta_info(df)
        return df, meta

    @staticmethod
    def get_meta_info(df: pd.DataFrame) -> dict:
        """获取数据集的元信息摘要"""
        return {
            "shape": df.shape,
            "columns": df.columns.tolist(),
            "dtypes": df.dtypes.astype(str).to_dict(),
            "missing_count": df.isnull().sum().to_dict(),
            "missing_pct": (df.isnull().sum() / len(df) * 100).round(2).to_dict(),
            "numeric_columns": df.select_dtypes(include=["number"]).columns.tolist(),
            "categorical_columns": df.select_dtypes(include=["object", "category"]).columns.tolist(),
            "datetime_columns": df.select_dtypes(include=["datetime"]).columns.tolist(),
            "memory_usage": f"{df.memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB",
        }

    @staticmethod
    def get_preview(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
        """获取数据预览（前N行）"""
        return df.head(n)

    @staticmethod
    def get_describe(df: pd.DataFrame) -> pd.DataFrame:
        """获取数值列的统计描述"""
        numeric_df = df.select_dtypes(include=["number"])
        if numeric_df.empty:
            return pd.DataFrame({"提示": ["数据集中没有数值列"]})
        return numeric_df.describe()

    @staticmethod
    def clean_data(
        df: pd.DataFrame,
        drop_na: bool = False,
        fill_na_strategy: Optional[str] = None,
        fill_value: Optional[float] = None,
    ) -> pd.DataFrame:
        """
        数据清洗
        - drop_na: 是否删除含缺失值的行
        - fill_na_strategy: "mean" / "median" / "mode" / "value"
        - fill_value: 当 strategy 为 "value" 时使用的填充值
        """
        df = df.copy()

        if drop_na:
            df = df.dropna()
            return df

        if fill_na_strategy:
            numeric_cols = df.select_dtypes(include=["number"]).columns
            for col in numeric_cols:
                if df[col].isnull().sum() > 0:
                    if fill_na_strategy == "mean":
                        df[col].fillna(df[col].mean(), inplace=True)
                    elif fill_na_strategy == "median":
                        df[col].fillna(df[col].median(), inplace=True)
                    elif fill_na_strategy == "mode":
                        df[col].fillna(df[col].mode()[0] if not df[col].mode().empty else 0, inplace=True)
                    elif fill_na_strategy == "value" and fill_value is not None:
                        df[col].fillna(fill_value, inplace=True)

        return df
