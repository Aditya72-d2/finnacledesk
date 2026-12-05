"""Quick test for split_into_rules"""
import build_index
from pathlib import Path

# Load and clean handbook
text = Path('handbook/finance-policy.md').read_text(encoding='utf-8')
cleaned = build_index.clean_markdown(text)

# Split into rules
rules = build_index.split_into_rules(cleaned)

print(f"Rules found: {len(rules)}")
print()

for rule in rules:
    print(f"{rule['rule_id']} - {rule['title']}")
    print(f"  Text length: {len(rule['text'])} chars")
    print(f"  Starts with: {rule['text'][:50]}...")
    print()

# Check FIN-001 specifically
fin001 = next(r for r in rules if r['rule_id'] == 'FIN-001')
print("FIN-001 checks:")
print(f"  Contains '2,500': {'2,500' in fin001['text']}")
print(f"  Contains 'FIN-003': {'FIN-003' in fin001['text']}")
print(f"  full_content starts with: {fin001['full_content'][:30]}")
