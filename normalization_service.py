"""Plain-text traceable summary."""
def build_summary(material: str, metadata: dict, trend: dict) -> str:
    return f"Material: {material}\nSource: {metadata}\nObservation: {trend.get('observation_start')} to {trend.get('observation_end')}\nTrend: {trend.get('trend_direction')}\nDisclaimer: purchasing negotiation reference only."
