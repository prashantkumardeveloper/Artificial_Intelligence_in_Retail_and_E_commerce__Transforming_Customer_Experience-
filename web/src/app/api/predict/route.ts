import { NextRequest, NextResponse } from "next/server";
import { getEvaluationArtifacts, predictPurchaseIntent } from "@/lib/retailEngine";

export async function GET() {
  return NextResponse.json(getEvaluationArtifacts());
}

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    const prediction = predictPurchaseIntent(body.features || body);
    return NextResponse.json(prediction);
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Prediction error" },
      { status: 400 },
    );
  }
}
