import subprocess
result = subprocess.run(['git', 'log', '--oneline', '-5'], capture_output=True, text=True, cwd=r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard')
print(result.stdout)