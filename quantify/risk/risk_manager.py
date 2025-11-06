def clamp_signal_by_risk(signal: int, position_pct: float, max_position_pct: float) -> int:
    if abs(position_pct) >= max_position_pct and signal > 0:
        return 0
    return signal

