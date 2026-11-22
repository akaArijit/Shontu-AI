with open('apps/web/src/components/BenchmarkGraph.tsx', 'r') as f:
    content = f.read()

# 1. Add dimmedFolioIds to Props interface
old_props = '''interface Props {
  layout: GraphLayout;
  clusters: BenchmarkGraphCluster[];
  visibleClusterIds: Set<string>;
  visibleFolioIds: Set<string>;
  matchedClusterIds: Set<string>;
  matchedFolioIds: Set<string>;
  matchCount: number;
  searchActive: boolean;
  filterKey: string;
  searchKey: string;
  selectedClusterId: string | null;
  selectedFolioId: string | null;
  onSelectCluster: (clusterId: string) => void;
  onSelectFolio: (folioId: string) => void;
  onClearSelection: () => void;
  fullscreen?: boolean;
  onToggleFullscreen?: () => void;
}'''

new_props = '''interface Props {
  layout: GraphLayout;
  clusters: BenchmarkGraphCluster[];
  visibleClusterIds: Set<string>;
  visibleFolioIds: Set<string>;
  matchedClusterIds: Set<string>;
  matchedFolioIds: Set<string>;
  dimmedFolioIds: Set<string>;
  matchCount: number;
  searchActive: boolean;
  filterKey: string;
  searchKey: string;
  selectedClusterId: string | null;
  selectedFolioId: string | null;
  onSelectCluster: (clusterId: string) => void;
  onSelectFolio: (folioId: string) => void;
  onClearSelection: () => void;
  fullscreen?: boolean;
  onToggleFullscreen?: () => void;
}'''

content = content.replace(old_props, new_props)

# 2. Add dimmedFolioIds to component function params
old_fn = '''const BenchmarkGraph = forwardRef<BenchmarkGraphHandle, Props>(
  function BenchmarkGraph(
    {
      layout,
      clusters,
      visibleClusterIds,
      visibleFolioIds,
      matchedClusterIds,
      matchedFolioIds,
      matchCount,
      searchActive,
      filterKey,
      searchKey,
      selectedClusterId,
      selectedFolioId,
      onSelectCluster,
      onSelectFolio,
      onClearSelection,
      fullscreen = false,
      onToggleFullscreen,
    },
    ref,
  ) {'''

new_fn = '''const BenchmarkGraph = forwardRef<BenchmarkGraphHandle, Props>(
  function BenchmarkGraph(
    {
      layout,
      clusters,
      visibleClusterIds,
      visibleFolioIds,
      matchedClusterIds,
      matchedFolioIds,
      dimmedFolioIds,
      matchCount,
      searchActive,
      filterKey,
      searchKey,
      selectedClusterId,
      selectedFolioId,
      onSelectCluster,
      onSelectFolio,
      onClearSelection,
      fullscreen = false,
      onToggleFullscreen,
    },
    ref,
  ) {'''

content = content.replace(old_fn, new_fn)

# 3. Update folio rendering to use dimmedFolioIds
old_folio_dimmed = '''const matched = matchedFolioIds.has(folio.id);
              const dimmed = searchActive && !matched;'''

new_folio_dimmed = '''const matched = matchedFolioIds.has(folio.id);
              const clientDimmed = dimmedFolioIds.has(folio.id);
              const dimmed = (searchActive && !matched) || clientDimmed;'''

content = content.replace(old_folio_dimmed, new_folio_dimmed)

# 4. Update folioLabels.map - keep implicit return but add dimmedFolioIds logic
# Original: {folioLabels.map((label) => ( <g>...</g> ))}
# We need to compute opacity before the return

old_labels_map = '''{folioLabels.map((label) => (
              <g
                key={`folio-label-${label.id}`}
                opacity={searchActive && !matchedFolioIds.has(label.id) ? 0.4 : 1}
                pointerEvents="none"
              >'''

new_labels_map = '''{folioLabels.map((label) => {
              const clientDimmed = dimmedFolioIds.has(label.id);
              const searchDimmed = searchActive && !matchedFolioIds.has(label.id);
              const opacity = searchDimmed || clientDimmed ? 0.4 : 1;
              return (
                <g
                  key={`folio-label-${label.id}`}
                  opacity={opacity}
                  pointerEvents="none"
                >'''

content = content.replace(old_labels_map, new_labels_map)

# 5. Fix the closing - change from implicit return implicit close to explicit return close
# Original:             ))}
# We need:             )}

old_labels_close = '''</text>
                )}
              </g>
            ))}
            </g>
          </g>'''

new_labels_close = '''</text>
                )}
              </g>
            )}
          </g>
          </g>'''

content = content.replace(old_labels_close, new_labels_close)

with open('apps/web/src/components/BenchmarkGraph.tsx', 'w') as f:
    f.write(content)

print("Done!")