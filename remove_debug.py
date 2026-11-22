import sys
sys.path.insert(0, 'apps/api/src')

# Read the file
with open('apps/api/src/mfd_dashboard/api/routes.py', 'r') as f:
    content = f.read()

# Remove the three debug endpoints
# Find the start of the first debug endpoint
start1 = content.find('@router.get("/debug/dashboard-mimic")')
if start1 == -1:
    print("Could not find first debug endpoint")
    sys.exit(1)

# Find the end of the first debug endpoint (next @router.get or @router.post)
end1 = content.find('\n\n@router.', content.find('@router.get("/debug/dashboard-mimic")') + 1)
if end1 == -1:
    end1 = content.find('\n\n@router.post', content.find('@router.get("/debug/dashboard-mimic")') + 1)
if end1 == -1:
    end1 = len(content)

# Remove first debug endpoint
content = content[:content.find('@router.get("/debug/dashboard-mimic")')] + content[end1:]

# Find the second debug endpoint
start2 = content.find('@router.get("/debug/dashboard-full")')
if start2 != -1:
    end2 = content.find('\n\n@router.', content.find('@router.get("/debug/dashboard-full")') + 1)
    if end2 == -1:
        end2 = len(content)
    content = content[:content.find('@router.get("/debug/dashboard-full")')] + content[end2:]

# Find the third debug endpoint
start3 = content.find('@router.get("/debug/benchmark-levels-diagnostic")')
if start3 != -1:
    end3 = content.find('\n\n@router.', content.find('@router.get("/debug/benchmark-levels-diagnostic")') + 1)
    if end3 == -1:
        end3 = len(content)
    content = content[:content.find('@router.get("/debug/benchmark-levels-diagnostic")')] + content[end3:]

# Write back
with open('apps/api/src/mfd_dashboard/api/routes.py', 'w') as f:
    f.write(content)

print("Debug endpoints removed successfully")