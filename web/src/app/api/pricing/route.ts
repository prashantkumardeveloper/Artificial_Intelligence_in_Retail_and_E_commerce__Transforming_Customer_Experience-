import { NextRequest, NextResponse } from "next/server";
import {
  calculateDynamicPrice,
  computePortfolioPricing,
  simulatePriceCurve,
} from "@/lib/retailEngine";

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    if (body.mode === "portfolio") {
      return NextResponse.json({
        portfolio: computePortfolioPricing(Number(body.demandSignal ?? 0.7)),
      });
    }
    const params = {
      basePrice: Number(body.basePrice ?? 1000),
      demandSignal: Number(body.demandSignal ?? 0.75),
      stockUnits: Number(body.stockUnits ?? 25),
      competitorPrice: body.competitorPrice ? Number(body.competitorPrice) : undefined,
      productRating: body.productRating ? Number(body.productRating) : 4.5,
      unitsSold30d: body.unitsSold30d ? Number(body.unitsSold30d) : 60,
      costPrice: body.costPrice ? Number(body.costPrice) : undefined,
      isEssential: Boolean(body.isEssential),
      maxSurgePct: body.maxSurgePct ? Number(body.maxSurgePct) : 0.25,
      maxDiscountPct: body.maxDiscountPct ? Number(body.maxDiscountPct) : 0.2,
    };
    const calculation = calculateDynamicPrice(params);
    const curve = simulatePriceCurve(params);
    return NextResponse.json({ calculation, curve });
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Pricing error" },
      { status: 400 },
    );
  }
}
