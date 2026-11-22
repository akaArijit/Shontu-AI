with open('apps/web/src/components/BenchmarkGraphClient.tsx', 'r') as f:
    content = f.read()

# Find the duplicate code in JSX
start = content.find('            // Compute performance counts within current benchmark context')
if start == -1:
    print("Not found!")
    exit(1)

# Find the end - the closing </div> that follows the handlers
end = content.find('            </div>', start)
if end == -1:
    print("End not found!")
    exit(1)

# Include the </div>
end += len('            </div>')

old_block = content[start:end]
print("FOUND BLOCK:")
print(old_block[:500])
print("---")
print(old_block[-200:])

# Remove it
new_content = content[:start] + content[end:]

with open('apps/web/src/components/BenchmarkGraphClient.tsx', 'w') as f:
    f.write(new_content)

print("Removed!")