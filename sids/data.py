
import re
import numpy as np
import pandas as pd


# The 39 features used by our model
LIVE_FEATURES = [

    "flow_duration",

    "total_fwd_packets",
    "total_backward_packets",

    "total_length_of_fwd_packets",
    "total_length_of_bwd_packets",

    "fwd_packet_length_max",
    "fwd_packet_length_min",
    "fwd_packet_length_mean",
    "fwd_packet_length_std",

    "bwd_packet_length_max",
    "bwd_packet_length_min",
    "bwd_packet_length_mean",
    "bwd_packet_length_std",

    "flow_bytes_s",
    "flow_packets_s",

    "flow_iat_mean",
    "flow_iat_std",
    "flow_iat_max",
    "flow_iat_min",

    "fwd_iat_total",
    "fwd_iat_mean",
    "fwd_iat_std",
    "fwd_iat_max",
    "fwd_iat_min",

    "bwd_iat_total",
    "bwd_iat_mean",
    "bwd_iat_std",
    "bwd_iat_max",
    "bwd_iat_min",

    "fin_flag_count",
    "syn_flag_count",
    "rst_flag_count",
    "psh_flag_count",
    "ack_flag_count",
    "urg_flag_count",

    "down_up_ratio",

    "average_packet_size",
    "avg_fwd_segment_size",
    "avg_bwd_segment_size"
]


# Standardize column names
def normalize_column(name):

    name = str(name).strip().lower()

    name = re.sub(r"[^a-z0-9]+", "_", name)

    return name.strip("_")


# Normalize all DataFrame column names
def normalize_frame(frame):

    frame = frame.copy()

    frame.columns = [
        normalize_column(column)
        for column in frame.columns
    ]

    if frame.columns.duplicated().any():

        duplicates = frame.columns[
            frame.columns.duplicated()
        ].tolist()

        raise ValueError(
            f"Duplicate columns after cleaning: {duplicates}"
        )

    return frame


# Select and convert our 39 features
def feature_frame(frame):

    frame = normalize_frame(frame)

    missing = [
        feature for feature in LIVE_FEATURES
        if feature not in frame.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required features: {missing}"
        )

    features = frame[LIVE_FEATURES].copy()

    for column in LIVE_FEATURES:

        features[column] = pd.to_numeric(
            features[column],
            errors="coerce"
        )

    features = features.replace(
        [np.inf, -np.inf],
        np.nan
    )

    return features


# Extract the target labels
def target_series(frame):

    frame = normalize_frame(frame)

    if "label" not in frame.columns:
        raise ValueError("Label column not found")

    labels = frame["label"].astype("string").str.strip()

    return labels
