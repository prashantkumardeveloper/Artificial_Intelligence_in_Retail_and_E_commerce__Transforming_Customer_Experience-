import { NextResponse } from "next/server";
import { getExplorerData } from "@/lib/retailEngine";

export async function GET() {
  return NextResponse.json(getExplorerData());
}
