from ledger_engine import audit_items

items = [
    {"name": "Rice", "qty": 2, "unit_price": 100},
    {"name": "Rice", "qty": 1, "unit_price": 100},
    {"name": "Oil", "qty": 1, "unit_price": 180}
]

history = {
    "Rice": 80,
    "Oil": 150
}

result = audit_items(items, history)

print(result)