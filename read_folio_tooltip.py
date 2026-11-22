with open('apps/web/src/components/BenchmarkGraph.tsx', 'r') as f:
    lines = f.readlines()

for i, line in enumerate(lines[482:559], start=483):
    print(f"{i}: {line.rstrip()}")