import { NextRequest, NextResponse } from "next/server";
import { respondToSupportQuery } from "@/lib/retailEngine";

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    const message = typeof body.message === "string" ? body.message : "";
    return NextResponse.json(respondToSupportQuery(message));
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Support engine error" },
      { status: 400 },
    );
  }
}
