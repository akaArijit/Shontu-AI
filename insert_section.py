with open(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\web\src\components\BenchmarkClient.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the location to insert - after the review-scheme-mappings section ends and before keyword-rules
marker = '</section>\n\n          <section id="keyword-rules"'

idx = content.find(marker)
if idx == -1:
    print('Marker not found')
else:
    with open('unmapped_section.tsx', 'r', encoding='utf-8') as f:
        new_section = f.read()
    
    new_content = content[:idx] + '</section>\n\n          ' + new_section + '\n\n          <section id="keyword-rules"'
    
    with open(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\web\src\components\BenchmarkClient.tsx', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print('Done!')