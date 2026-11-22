with open('apps/web/src/components/BenchmarkGraph.tsx', 'r') as f:
    content = f.read()

# The issue is the closing of folioLabels.map - need to keep two </g> after the map
# Current (wrong):
#             )}
#           </g>
#           </g>
# Should be:
#             ))}
#           </g>
#           </g>

old_close = '''</text>
                )}
              </g>
            )}
          </g>
          </g>'''

new_close = '''</text>
                )}
              </g>
            ))}
          </g>
          </g>'''

content = content.replace(old_close, new_close)

with open('apps/web/src/components/BenchmarkGraph.tsx', 'w') as f:
    f.write(content)

print("Done!")