import { Hono } from "hono";
import { Env } from "../types";

export const settlementsRouter = new Hono<{ Bindings: Env }>();

/**
 * POST /settlements/confirm
 *
 * Called by the on-chain settlement keeper after BaskMarketplace.settleOrder()
 * is mined. Records the tx hash and marks the order as filled.
 */
settlementsRouter.post("/confirm", async (c) => {
  const body = await c.req.json<{
    orderId: string;
    txHash: string;
    sellerSig: string;
    buyerSig: string;
    blockNumber: number;
  }>();

  if (!body.orderId || !body.txHash) {
    return c.json({ error: "orderId and txHash are required" }, 400);
  }

  const row = await c.env.DB.prepare(
    "SELECT * FROM orders WHERE order_id = ? AND status = 'matched'"
  )
    .bind(body.orderId)
    .first<{ order_id: string }>();

  if (!row) {
    return c.json({ error: "Matched order not found" }, 404);
  }

  const now = Math.floor(Date.now() / 1000);
  await c.env.DB.prepare(
    `UPDATE orders
     SET status = 'filled', settlement_tx_hash = ?, seller_sig = ?, buyer_sig = ?,
         updated_at = ?
     WHERE order_id = ?`
  )
    .bind(body.txHash, body.sellerSig, body.buyerSig, now, body.orderId)
    .run();

  // Archive to R2 for long-term record
  const archiveKey = `settlements/${now}/${body.orderId}.json`;
  await c.env.ORDER_ARCHIVE.put(
    archiveKey,
    JSON.stringify({ ...body, filledAt: now }),
    { httpMetadata: { contentType: "application/json" } }
  );

  return c.json({ orderId: body.orderId, status: "filled", txHash: body.txHash });
});

/**
 * GET /settlements/:orderId
 *
 * Retrieve settlement details for a filled order.
 */
settlementsRouter.get("/:orderId", async (c) => {
  const orderId = c.req.param("orderId");
  const row = await c.env.DB.prepare(
    "SELECT order_id, settlement_tx_hash, seller_sig, buyer_sig, updated_at FROM orders WHERE order_id = ? AND status = 'filled'"
  )
    .bind(orderId)
    .first<{
      order_id: string;
      settlement_tx_hash: string;
      seller_sig: string;
      buyer_sig: string;
      updated_at: number;
    }>();

  if (!row) return c.json({ error: "Settlement not found" }, 404);

  return c.json({
    orderId: row.order_id,
    txHash: row.settlement_tx_hash,
    sellerSig: row.seller_sig,
    buyerSig: row.buyer_sig,
    filledAt: row.updated_at,
  });
});
