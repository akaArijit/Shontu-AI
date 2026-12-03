/**
 * MFD Dashboard UI Component Library
 * Hallmark-style design system for a premium financial dashboard
 */

// Core components
export { Button } from "./Button";
export { Input } from "./Input";
export { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "./Card";
export { Badge } from "./Badge";
export { Dialog, ConfirmDialog } from "./Dialog";
export { ToastContainer, useToast } from "./Toast";
export type { Toast } from "./Toast";
export { Tooltip } from "./Tooltip";
export { Skeleton, SkeletonCard, SkeletonTable } from "./Skeleton";
export { EmptyState, EmptyStateCard } from "./EmptyState";
export { ErrorState, InlineError } from "./ErrorState";
export { Spinner, LoadingOverlay, InlineLoading, ButtonLoading, PageLoading } from "./LoadingState";
export { Tabs, TabPanel } from "./Tabs";
export { Accordion, AccordionItem } from "./Accordion";
export { DropdownMenu, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuLabel, DropdownMenuShortcut } from "./DropdownMenu";

// Re-export types
export type {
  DashboardResponse,
  PreviewResponse,
  ConfirmResponse,
  DashboardSummary,
  FolioRow,
  BusinessReviewResponse,
  BenchmarkGraphResponse,
  BenchmarkMappingItem,
  BenchmarkMappingResponse,
  FolioDetail,
  FolioPrimaryStatus,
} from "@/lib/types";