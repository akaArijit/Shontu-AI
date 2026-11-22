content = open(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\web\src\components\BenchmarkClient.tsx', 'rb').read()

# Check for non-ASCII characters
for i, byte in enumerate(content):
    if byte > 127:
        print(f'Non-ASCII byte at position {i}: {byte} ({chr(byte) if byte < 256 else "?"})')
        # Show context
        start = max(0, i-20)
        end = min(len(content), i+20)
        print(f'Context: {content[start:end]}')
        break
else:
    print('No non-ASCII bytes found')

# Check for BOM
if content.startswith(b'\xef\xbb\xbf'):
    print('UTF-8 BOM found')
elif content.startswith(b'\xff\xfe') or content.startswith(b'\xfe\xff'):
    print('UTF-16 BOM found')
else:
    print('No BOM found')