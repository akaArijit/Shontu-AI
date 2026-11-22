content = open(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\web\src\components\BenchmarkClient.tsx', 'r', encoding='utf-8').read()

# Check for unclosed string literals
in_string = False
string_char = None
for i, char in enumerate(content):
    if char in ('"', "'", "`") and (i == 0 or content[i-1] != '\\'):
        if not in_string:
            in_string = True
            string_char = char
        elif char == string_char:
            in_string = False
            string_char = None

if in_string:
    print(f"Unclosed string at end of file: {string_char}")
else:
    print("No unclosed strings found")

# Also check for potential issues with template literals
# Check for unclosed template literals
in_template = False
for i, char in enumerate(content):
    if char == '`' and (i == 0 or content[i-1] != '\\'):
        in_template = not in_template

if in_template:
    print("Unclosed template literal found")
else:
    print("No unclosed template literals found")