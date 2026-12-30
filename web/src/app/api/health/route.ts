import { NextResponse } from "next/server";
import { APP_META } from "@/lib/config";

export async function GET() {
  return NextResponse.json({
    status: "ok",
    app: APP_META.name,
    version: APP_META.version,
    timestamp: new Date().toISOString(),
  });
}
