import { NextResponse } from "next/server";
import { getResearchComparison } from "@/lib/retailEngine";

export async function GET() {
  return NextResponse.json(getResearchComparison());
}
