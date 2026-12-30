import { NextRequest, NextResponse } from "next/server";
import { computeRetailAnalytics } from "@/lib/retailEngine";

export async function GET(req: NextRequest) {
  const catsParam = req.nextUrl.searchParams.get("categories");
  const tiersParam = req.nextUrl.searchParams.get("tiers");
  const categories = catsParam ? catsParam.split(",").filter(Boolean) : undefined;
  const tiers = tiersParam ? tiersParam.split(",").filter(Boolean) : undefined;
  return NextResponse.json(computeRetailAnalytics({ categories, tiers }));
}
