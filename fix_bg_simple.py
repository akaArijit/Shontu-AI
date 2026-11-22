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

# 4. Update folioLabels.map - keep implicit return but add dimmedFolioIds to opacity
# Original opacity: {searchActive && !matchedFolioIds.has(label.id) ? 0.4 : 1}
# New: {(searchActive && !matchedFolioIds.has(label.id)) || dimmedFolioIds.has(label.id) ? 0.4 : 1}

old_labels_opacity = '''opacity={searchActive && !matchedFolioIds.has(label.id) ? 0.4 : 1}'''

new_labels_opacity = '''opacity={(searchActive && !matchedFolioIds.has(label.id)) || dimmedFolioIds.has(label.id) ? 0.4 : 1}'''

content = content.replace(old_labels_opacity, new_labels_opacity)

with open('apps/web/src/components/BenchmarkGraph.tsx', 'w') as f:
    f.write(content)

print("Done!")