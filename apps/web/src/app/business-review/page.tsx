import type { Metadata } from "next";
import BusinessReviewClient from "@/components/BusinessReviewClient";

export const metadata: Metadata = {
  title: "Business Review | MFD Portfolio Dashboard",
  description:
    "Business review of underperformers, data gaps, concentration and coverage.",
};

export const dynamic = "force-dynamic";

export default function BusinessReviewPage() {
  return <BusinessReviewClient />;
}