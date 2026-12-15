"""Shared feature engineering for DARKnode (used by training and the web app)."""
import numpy as np
import pandas as pd

PROTO_MAP = {"tcp": "tcp", "udp": "udp", "icmp": "icmp"}
TOP_SERVICES = ["http", "https", "dns", "domain_u", "ftp", "ftp_data", "smtp",
                "ssh", "telnet", "private", "eco_i", "ecr_i", "other", "ssl"]
TOP_STATES = ["SF", "S0", "REJ", "RSTO", "RSTR", "SH", "FIN", "INT", "CON", "other"]

CAT_FEATURES = ["protocol", "service", "state"]
NUM_FEATURES = ["log_duration", "log_total_bytes", "log_bytes_per_sec",
                "log_packets", "mean_packet_size", "bytes_ratio"]


def norm_protocol(v):
    s = str(v).strip().lower()
    return PROTO_MAP.get(s, "other")


def norm_service(v):
    s = str(v).strip().lower()
    return s if s in TOP_SERVICES else "other"


def norm_state(v):
    s = str(v).strip().upper()
    return s if s in TOP_STATES else "other"


def engineer(df: pd.DataFrame) -> pd.DataFrame:
    """df needs: duration, src_bytes, dst_bytes, src_pkts, dst_pkts, protocol, service, state"""
    out = pd.DataFrame(index=df.index)
    dur = pd.to_numeric(df.get("duration", 0), errors="coerce").fillna(0).clip(lower=0, upper=1e7)
    sb = pd.to_numeric(df.get("src_bytes", 0), errors="coerce").fillna(0).clip(lower=0, upper=1e12)
    db = pd.to_numeric(df.get("dst_bytes", 0), errors="coerce").fillna(0).clip(lower=0, upper=1e12)
    sp = pd.to_numeric(df.get("src_pkts", 0), errors="coerce").fillna(0).clip(lower=0, upper=1e9)
    dp = pd.to_numeric(df.get("dst_pkts", 0), errors="coerce").fillna(0).clip(lower=0, upper=1e9)
    total = sb + db
    pkts = sp + dp
    out["log_duration"] = np.log1p(dur)
    out["log_total_bytes"] = np.log1p(total)
    out["log_bytes_per_sec"] = np.log1p(total / np.maximum(dur, 1e-3))
    out["log_packets"] = np.log1p(pkts)
    out["mean_packet_size"] = (total / np.maximum(pkts, 1)).clip(0, 65535)
    out["bytes_ratio"] = (sb / (db + 1)).clip(0, 1e4)
    out["protocol"] = df.get("protocol", "other").map(norm_protocol)
    out["service"] = df.get("service", "other").map(norm_service)
    out["state"] = df.get("state", "other").map(norm_state)
    return out


def to_matrix(eng: pd.DataFrame, categories: dict) -> pd.DataFrame:
    """One-hot the categoricals using the training category lists (stable column order)."""
    X = eng[NUM_FEATURES].astype(float).copy()
    for col in CAT_FEATURES:
        allowed = categories[col]
        for v in allowed:
            X[f"{col}={v}"] = (eng[col] == v).astype(np.int8)
    return X
