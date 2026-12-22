import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest

# Isolation Forest scores run from about -0.4 (ordinary) to -1 (isolated). A fixed cut-off flags
# rows that really stand out. A fixed share, such as "the worst 5%", would flag clean data too.
ANOMALY_CUTOFF = -0.65
MIN_ROWS_FOR_ANOMALIES = 20


class DataAnalyzer:
    def __init__(self, df: pd.DataFrame):
        if df.empty:
            raise ValueError("The dataset has no rows")
        self.df = df

    def run_full_analysis(self):
        self._anomalies = self.detect_anomalies()
        return {
            "basic_info": self.get_basic_info(),
            "missing_values": self.check_missing_values(),
            "duplicates": self.check_duplicates(),
            "data_types": self.check_data_types(),
            "inconsistencies": self.check_inconsistencies(),
            "anomalies": self._anomalies,
            "quality_score": self.calculate_quality_score(),
            "column_profiles": self.profile_columns(),
        }
    
    def get_basic_info(self):
        return {
            "rows": int(self.df.shape[0]),
            "columns": int(self.df.shape[1]),
            "column_names": list(self.df.columns),
            "size_kb": round(self.df.memory_usage(deep=True).sum() / 1024, 2)
        }
    
    def check_missing_values(self):
        missing = self.df.isnull().sum()
        return {
            col: {
                "count": int(missing[col]),
                "percentage": round((missing[col] / len(self.df)) * 100, 2)
            }
            for col in self.df.columns if missing[col] > 0
        }
    
    def check_duplicates(self):
        duplicate_count = int(self.df.duplicated().sum())
        return {
            "count": duplicate_count,
            "percentage": round((duplicate_count / len(self.df)) * 100, 2),
            "duplicate_rows": self.df[self.df.duplicated()].head(5).astype(str).to_dict(orient="records")
        }
    
    def check_data_types(self):
        return {col: str(dtype) 
                for col, dtype in self.df.dtypes.items()}
    
    def check_inconsistencies(self):
        issues = {}
        for col in self.df.select_dtypes(exclude=["number", "bool", "datetime"]).columns:
            # Check mixed cases
            unique_vals = self.df[col].dropna().unique()
            trimmed = {str(v).strip() for v in unique_vals}
            if len({v.lower() for v in trimmed}) < len(trimmed):
                found = ["Mixed case"]
            else:
                found = []
            
            # Check extra spaces
            if any(str(v) != str(v).strip() for v in unique_vals):
                found.append("Extra spaces")
            if found:
                issues[col] = ", ".join(found)
        
        return issues
    
    def detect_anomalies(self):
        numeric = self.df.select_dtypes(include="number")
        numeric = numeric.replace([np.inf, -np.inf], np.nan).dropna(axis=1, how="all")
        if numeric.shape[1] == 0 or len(numeric) < MIN_ROWS_FOR_ANOMALIES:
            return {}

        # Fill gaps with the median, so a missing value is not mistaken for an outlier.
        numeric = numeric.fillna(numeric.median())
        scores = IsolationForest(random_state=42).fit(numeric).score_samples(numeric)
        flagged = np.flatnonzero(scores < ANOMALY_CUTOFF)
        worst_first = flagged[np.argsort(scores[flagged])]
        return {
            "total_anomalies": int(len(flagged)),
            "anomaly_percentage": round(len(flagged) / len(self.df) * 100, 2),
            "row_numbers": [int(i) + 1 for i in worst_first[:10]],
        }

    def calculate_quality_score(self):
        score = 100
        
        # Deduct for missing values
        missing_pct = self.df.isnull().mean().mean() * 100
        score -= min(missing_pct * 2, 30)
        
        # Deduct for duplicates
        dup_pct = (self.df.duplicated().sum() / len(self.df)) * 100
        score -= min(dup_pct * 2, 20)
        
        # Deduct for inconsistencies
        inconsistency_count = len(self.check_inconsistencies())
        score -= min(inconsistency_count * 5, 25)
        
        # Deduct for anomalies
        anomalies = getattr(self, "_anomalies", None) or self.detect_anomalies()
        anomaly_pct = anomalies.get("anomaly_percentage", 0)
        score -= min(anomaly_pct, 25)
        
        return round(max(score, 0), 2)
    
    def profile_columns(self):
        profiles = {}
        for col in self.df.columns:
            profile = {"dtype": str(self.df[col].dtype)}
            if pd.api.types.is_numeric_dtype(self.df[col]) and not pd.api.types.is_bool_dtype(self.df[col]):
                profile.update({
                    "min": float(self.df[col].min()) if not pd.isna(self.df[col].min()) else None,
                    "max": float(self.df[col].max()) if not pd.isna(self.df[col].max()) else None,
                    "mean": float(self.df[col].mean()) if not pd.isna(self.df[col].mean()) else None,
                    "std": float(self.df[col].std()) if not pd.isna(self.df[col].std()) else None,
                })
            else:
                profile.update({
                    "unique_values": int(self.df[col].nunique()),
                    "top_values": {str(k): int(v) for k, v in self.df[col].value_counts().head(3).items()}
                })
            profiles[col] = profile
        return profiles
