import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest

class DataAnalyzer:
    def __init__(self, df: pd.DataFrame):
        self.df = df
    
    def run_full_analysis(self):
        return {
            "basic_info": self.get_basic_info(),
            "missing_values": self.check_missing_values(),
            "duplicates": self.check_duplicates(),
            "data_types": self.check_data_types(),
            "inconsistencies": self.check_inconsistencies(),
            "anomalies": self.detect_anomalies(),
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
            "duplicate_rows": self.df[self.df.duplicated()].head(5).to_dict()
        }
    
    def check_data_types(self):
        return {col: str(dtype) 
                for col, dtype in self.df.dtypes.items()}
    
    def check_inconsistencies(self):
        issues = {}
        for col in self.df.select_dtypes(include="object").columns:
            # Check mixed cases
            unique_vals = self.df[col].dropna().unique()
            lower_vals = [str(v).lower() for v in unique_vals]
            if len(set(lower_vals)) < len(unique_vals):
                issues[col] = "Mixed case inconsistency detected"
            
            # Check extra spaces
            if any(str(v) != str(v).strip() for v in unique_vals):
                issues[col] = issues.get(col, "") + " | Extra spaces detected"
        
        return issues
    
    def detect_anomalies(self):
        anomalies = {}
        numeric_cols = self.df.select_dtypes(include=np.number).columns
        
        if len(numeric_cols) > 0:
            clf = IsolationForest(contamination=0.05, random_state=42)
            numeric_data = self.df[numeric_cols].fillna(0)
            predictions = clf.fit_predict(numeric_data)
            anomaly_count = int((predictions == -1).sum())
            anomalies["total_anomalies"] = anomaly_count
            anomalies["anomaly_percentage"] = round(
                (anomaly_count / len(self.df)) * 100, 2
            )
        
        return anomalies
    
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
        anomalies = self.detect_anomalies()
        anomaly_pct = anomalies.get("anomaly_percentage", 0)
        score -= min(anomaly_pct, 25)
        
        return round(max(score, 0), 2)
    
    def profile_columns(self):
        profiles = {}
        for col in self.df.columns:
            profile = {"dtype": str(self.df[col].dtype)}
            if self.df[col].dtype in [np.float64, np.int64]:
                profile.update({
                    "min": float(self.df[col].min()) if not pd.isna(self.df[col].min()) else None,
                    "max": float(self.df[col].max()) if not pd.isna(self.df[col].max()) else None,
                    "mean": float(self.df[col].mean()) if not pd.isna(self.df[col].mean()) else None,
                    "std": float(self.df[col].std()) if not pd.isna(self.df[col].std()) else None,
                })
            else:
                profile.update({
                    "unique_values": int(self.df[col].nunique()),
                    "top_values": self.df[col].value_counts().head(3).to_dict()
                })
            profiles[col] = profile
        return profiles