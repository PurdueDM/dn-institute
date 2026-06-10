import { Hono } from "hono";
import { Env, Order, OrderStatus } from "../types";
import crypto from "node:crypto";

export const ordersRouter = new Hono<{ Bindings: Env }>();

// POST /orders — Submit a new sell order
ordersRouter.post("/", async (c) => {
  const body = await c.req.json<Omit<Order, "orderId" | "status" | "createdAt" | "updatedAt" | "buyer">>();

  if (!body.seller || !body.fromTokenId || !body.fromAmount || !body.deadline) {
    return c.json({ error: "Missing required fields: seller, fromTokenId, fromAmount, deadline" }, 400);
  }

  const now = Math.floor(Date.now() / 1000);
  if (body.deadline <= now) {
    return c.json({ error: "Deadline must be in the future" }, 400);
  }

  const orderId = crypto.randomUUID();
  const order: Order = {
    orderId,
    seller: body.seller.toLowerCase(),
    buyer: null,
    fromTokenId: body.fromTokenId,
    toTokenId: body.toTokenId || "0",
    fromAmount: body.fromAmount,
    toAmount: body.toAmount || "0",
    priceUsdcPerKwh: body.priceUsdcPerKwh,
    status: "open",
    deadline: body.deadline,
    createdAt: now,
    updatedAt: now,
  };

  await c.env.DB.prepare(
    `INSERT INTO orders
     (order_id, seller, buyer, from_token_id, to_token_id, from_amount, to_amount,
      price_usdc_per_kwh, status, deadline, created_at, updated_at)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`
  )
    .bind(
      order.orderId, order.seller, order.buyer,
      order.fromTokenId, order.toTokenId,
      order.fromAmount, order.toAmount,
      order.priceUsdcPerKwh, order.status,
      order.deadline, order.createdAt, order.updatedAt
    )
    .run();

  return c.json(order, 201);
});

// GET /orders — List open orders with optional token filters
ordersRouter.get("/", async (c) => {
  const fromToken = c.req.query("fromTokenId");
  const toToken = c.req.query("toTokenId");
  const status = (c.req.query("status") as OrderStatus) || "open";
  const limit = Math.min(parseInt(c.req.query("limit") || "50"), 200);

  let query = "SELECT * FROM orders WHERE status = ?";
  const params: (string | number)[] = [status];

  if (fromToken) {
    query += " AND from_token_id = ?";
    params.push(fromToken);
  }
  if (toToken) {
    query += " AND to_token_id = ?";
    params.push(toToken);
  }
  query += " ORDER BY price_usdc_per_kwh ASC, created_at ASC LIMIT ?";
  params.push(limit);

  const result = await c.env.DB.prepare(query).bind(...params).all<Record<string, unknown>>();
  const orders = result.results.map(dbRowToOrder);
  return c.json({ orders, count: orders.length });
});

// GET /orders/:orderId — Single order
ordersRouter.get("/:orderId", async (c) => {
  const orderId = c.req.param("orderId");
  const row = await c.env.DB.prepare("SELECT * FROM orders WHERE order_id = ?")
    .bind(orderId)
    .first<Record<string, unknown>>();
  if (!row) return c.json({ error: "Order not found" }, 404);
  return c.json(dbRowToOrder(row));
});

// DELETE /orders/:orderId — Cancel (seller only, verified by signature check off-chain)
ordersRouter.delete("/:orderId", async (c) => {
  const orderId = c.req.param("orderId");
  const body = await c.req.json<{ seller: string; signature: string }>();

  const row = await c.env.DB.prepare("SELECT * FROM orders WHERE order_id = ?")
    .bind(orderId)
    .first<Record<string, unknown>>();

  if (!row) return c.json({ error: "Order not found" }, 404);
  if (String(row.status) !== "open") return c.json({ error: "Order is not open" }, 409);
  if (String(row.seller) !== body.seller.toLowerCase()) {
    return c.json({ error: "Only the seller can cancel" }, 403);
  }

  const now = Math.floor(Date.now() / 1000);
  await c.env.DB.prepare(
    "UPDATE orders SET status = 'cancelled', updated_at = ? WHERE order_id = ?"
  )
    .bind(now, orderId)
    .run();

  return c.json({ orderId, status: "cancelled" });
});

// POST /orders/match — Match a buy order to an open sell order
ordersRouter.post("/match", async (c) => {
  const body = await c.req.json<{
    sellOrderId: string;
    buyer: string;
    toAmount: string;    // kWh buyer wants to give
    toTokenId: string;   // token buyer is giving (or USDC)
  }>();

  const sellRow = await c.env.DB.prepare("SELECT * FROM orders WHERE order_id = ? AND status = 'open'")
    .bind(body.sellOrderId)
    .first<Record<string, unknown>>();

  if (!sellRow) return c.json({ error: "Open sell order not found" }, 404);

  const now = Math.floor(Date.now() / 1000);

  // Update sell order to matched status
  await c.env.DB.prepare(
    "UPDATE orders SET status = 'matched', buyer = ?, to_token_id = ?, to_amount = ?, updated_at = ? WHERE order_id = ?"
  )
    .bind(body.buyer.toLowerCase(), body.toTokenId, body.toAmount, now, body.sellOrderId)
    .run();

  // Return the settlement payload for both parties to sign (EIP-712 structure)
  const settlementPayload = {
    domain: {
      name: "BaskMarketplace",
      version: "1",
      chainId: 80002,  // Polygon Amoy
      verifyingContract: "REPLACE_WITH_DEPLOYED_ADDRESS",
    },
    types: {
      Order: [
        { name: "seller", type: "address" },
        { name: "buyer", type: "address" },
        { name: "fromTokenId", type: "uint256" },
        { name: "toTokenId", type: "uint256" },
        { name: "fromAmount", type: "uint256" },
        { name: "toAmount", type: "uint256" },
        { name: "platformFeeBps", type: "uint256" },
        { name: "nonce", type: "uint256" },
        { name: "deadline", type: "uint256" },
      ],
    },
    value: {
      seller: sellRow.seller,
      buyer: body.buyer.toLowerCase(),
      fromTokenId: sellRow.from_token_id,
      toTokenId: body.toTokenId,
      fromAmount: sellRow.from_amount,
      toAmount: body.toAmount,
      platformFeeBps: 250,  // 2.5%
      nonce: 0,  // Settler must fetch actual nonce from contract
      deadline: sellRow.deadline,
    },
  };

  return c.json({
    orderId: body.sellOrderId,
    status: "matched",
    settlementPayload,
  });
});

function dbRowToOrder(row: Record<string, unknown>): Order {
  return {
    orderId: String(row.order_id),
    seller: String(row.seller),
    buyer: row.buyer ? String(row.buyer) : null,
    fromTokenId: String(row.from_token_id),
    toTokenId: String(row.to_token_id),
    fromAmount: String(row.from_amount),
    toAmount: String(row.to_amount),
    priceUsdcPerKwh: Number(row.price_usdc_per_kwh),
    status: String(row.status) as OrderStatus,
    deadline: Number(row.deadline),
    createdAt: Number(row.created_at),
    updatedAt: Number(row.updated_at),
    sellerSig: row.seller_sig ? String(row.seller_sig) : undefined,
    buyerSig: row.buyer_sig ? String(row.buyer_sig) : undefined,
    settlementTxHash: row.settlement_tx_hash ? String(row.settlement_tx_hash) : undefined,
  };
}
