from collections import defaultdict

def audit_items(current_items: list[dict], history_prices: dict[str, float] | None = None) -> dict:
    history_prices = {k.lower().strip(): v for k, v in (history_prices or {}).items()}
    seen = defaultdict(int)
    flags = []
    potential_savings = 0.0
    computed_total = 0.0

    for item in current_items:
        name = item["name"].strip()
        key = name.lower()
        qty = float(item.get("qty", 1))
        price = float(item.get("unit_price", 0))
        line_total = round(qty * price, 2)
        computed_total += line_total
        seen[key] += 1

        if seen[key] > 1:
            flags.append({"type": "duplicate", "item": name, "impact": line_total})
            potential_savings += line_total

        if seen[key] == 1 and key in history_prices and price > history_prices[key]:
            drift = round((price - history_prices[key]) * qty, 2)
            flags.append({
                "type": "price_drift",
                "item": name,
                "previous_price": history_prices[key],
                "current_price": price,
                "impact": drift,
            })
            potential_savings += drift

    return {
        "computed_total": round(computed_total, 2),
        "potential_savings": round(potential_savings, 2),
        "flags": flags,
        "verdict": "FLAG" if flags else "APPROVE",
    }