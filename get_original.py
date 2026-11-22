import subprocess
result = subprocess.run(['git', 'show', 'HEAD:apps/web/src/components/BenchmarkClient.tsx'], capture_output=True, text=True, cwd=r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard')
lines = result.stdout.split('\n')
print(f'Total lines: {len(lines)}')
print('Last 50 lines:')
print('\n'.join(lines[-50:]))