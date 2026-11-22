content = open(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\web\src\components\BenchmarkClient.tsx', 'r', encoding='utf-8').read()

# The issue is: the ternary has an extra closing brace
# Structure: ))}\n                  )}\n                </tbody>
old = content[56300:56500]
print(repr(content[56318:56360]))

# Find the exact pattern
idx = content.find('))}\n                  )}\n                </tbody>')
if idx >= 0:
    print('Found at:', idx)
else:
    # Try without exact whitespace
    import re
    matches = list(re.finditer(r'\)\)\}\s*\)\}', content))
    for m in matches:
        print(f'Found at {m.start()}: {repr(content[m.start():m.start()+50])}')