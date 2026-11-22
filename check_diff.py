import subprocess
result = subprocess.run(['git', 'diff', 'HEAD', 'apps/web/src/components/BenchmarkClient.tsx'], capture_output=True, text=True, cwd=r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard')
print(result.stdout)
print(result.stderr)