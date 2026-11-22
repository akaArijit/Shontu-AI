import subprocess
result = subprocess.run(['git', 'show', 'HEAD:apps/web/src/components/BenchmarkGraph.tsx'], capture_output=True, text=True)
lines = result.stdout.split('\n')
for i, line in enumerate(lines[1555:1700], start=1556):
    print(f"{i}: {line}")