import { NextRequest, NextResponse } from "next/server";
import { findSimilarProducts, recommendProducts } from "@/lib/retailEngine";

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    if (body.mode === "similar" && body.productId) {
      return NextResponse.json({
        similar: findSimilarProducts(String(body.productId), Number(body.topK || 4)),
      });
    }
    const result = recommendProducts({
      customerId: body.customerId ?? null,
      category: body.category ?? null,
      maxBudget: body.maxBudget !== undefined && body.maxBudget !== null ? Number(body.maxBudget) : null,
      minRating: body.minRating !== undefined ? Number(body.minRating) : 0,
      searchQuery: body.searchQuery ?? null,
      preferenceTags: Array.isArray(body.preferenceTags) ? body.preferenceTags : [],
      inStockOnly: body.inStockOnly !== undefined ? Boolean(body.inStockOnly) : true,
      topK: body.topK !== undefined ? Number(body.topK) : 6,
      wContent: body.wContent !== undefined ? Number(body.wContent) : 0.45,
      wCollab: body.wCollab !== undefined ? Number(body.wCollab) : 0.35,
      wRating: body.wRating !== undefined ? Number(body.wRating) : 0.2,
    });
    return NextResponse.json(result);
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Recommendation error" },
      { status: 400 },
    );
  }
}
