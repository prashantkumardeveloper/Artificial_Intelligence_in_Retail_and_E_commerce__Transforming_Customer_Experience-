import { NextResponse } from "next/server";
import { getOverviewData } from "@/lib/retailEngine";

export async function GET() {
  try {
    return NextResponse.json(getOverviewData());
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Failed to load overview" },
      { status: 500 },
    );
  }
}
