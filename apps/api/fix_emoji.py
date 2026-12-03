with open('validate_transaction_export.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace all emoji characters
replacements = {
    '\u2705': '[OK]',      # ✅
    '\u274c': '[FAIL]',    # ❌
    '\u26a0\ufe0f': '[WARN]',  # ⚠️
    '\U0001f4c5': '[DATE]',    # 📅
    '\U0001f4b0': '[MONEY]',   # 💰
    '\U0001f504': '[DUP]',     # 🔄
    '\U0001f4cb': '[SCHEME]',  # 📋
    '\U0001f464': '[CLIENT]',  # 👤
    '\U0001f50d': '[SEARCH]',  # 🔍
    '\U0001f4ca': '[COVERAGE]', # 📊
    '\U0001f4a1': '[INFO]',    # 💡
}

for old, new in replacements.items():
    content = content.replace(old, new)

with open('validate_transaction_export.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('Done replacing emojis')