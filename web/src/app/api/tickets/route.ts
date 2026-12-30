import { NextRequest, NextResponse } from "next/server";
import { addSupportTicket, getTickets } from "@/lib/retailEngine";

export async function GET() {
  return NextResponse.json({ tickets: getTickets() });
}

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    const { customerName, customerEmail, orderId, issueCategory, priority, subject, description } = body;
    if (
      !customerName?.trim() ||
      !customerEmail?.includes("@") ||
      !subject?.trim() ||
      !description?.trim()
    ) {
      return NextResponse.json(
        { error: "Name, valid email, subject, and details are required." },
        { status: 400 },
      );
    }
    const created = addSupportTicket({
      customerName,
      customerEmail,
      orderId,
      issueCategory: issueCategory || "Order Tracking",
      priority: priority || "Medium",
      subject,
      description,
    });
    return NextResponse.json({ ticket: created, tickets: getTickets() }, { status: 201 });
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Ticket creation error" },
      { status: 400 },
    );
  }
}
