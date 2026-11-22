with open(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\api\src\mfd_dashboard\dashboard.py', 'r') as f:
    content = f.read()

# Find the return statement and replace it
old = '    ]\n\n    return {\n        "summary": summary,'
new = '    ]\n\n    result = {\n        "summary": summary,'
if old in content:
    content = content.replace(old, new)
    print('Found and replaced return')
else:
    print('NOT FOUND return')
    idx = content.find('    return {')
    if idx >= 0:
        print(repr(content[idx-20:idx+50]))

# Also fix the end - remove the dead code
old2 = '        }\n    }\n    \n    # Cache the result\n    set_dashboard_cache(result)\n    return result'
new2 = '        }\n    }\n    \n    # Cache the result\n    set_dashboard_cache(result)\n    return result'
if old2 in content:
    content = content.replace(old2, new2)
    print('Found and replaced end')
else:
    print('End NOT FOUND')
    idx = content.find('set_dashboard_cache')
    if idx >= 0:
        print(repr(content[idx-50:idx+100]))

with open(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\api\src\mfd_dashboard\dashboard.py', 'w') as f:
    f.write(content)
print('Done')