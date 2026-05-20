/**
 * Bask Marketplace — Cloudflare Worker
 *
 * Off-chain order book with on-chain settlement for flex-point token trading.
 *
 * Routes:
 *   POST /orders              — Submit a new sell order
 *   GET  /orders/:orderId     — Get order details
 *   GET  /orders              — List open orders (filter by fromTokenId or toTokenId)
 *   DELETE /orders/:orderId   — Cancel an order (seller only, must sign)
 *   POST /orders/match        — Match two orders (Bask settler, generates settlement payload)
 *   GET  /tokens/:tokenId     — Token metadata + TWAP price
 *   GET  /tokens              — All active token markets
 *   POST /settlements/confirm — Record settlement tx hash after on-chain fill
 *   GET  /health              — Health check
 *
 * Scheduled (hourly cron): expire stale orders, update TWAP oracle
 */

import { Hono } from "hono";
import { Env, Order, OrderStatus } from "./types";
import { ordersRouter } from "./routes/orders";
import { tokensRouter } from "./routes/tokens";
import { settlementsRouter } from "./routes/settlements";

const app = new Hono<{ Bindings: Env }>();

// API key authentication middleware (all routes except /health)
app.use("/orders/*", authMiddleware);
app.use("/tokens/*", authMiddleware);
app.use("/settlements/*", authMiddleware);

async function authMiddleware(c: any, next: () => Promise<void>) {
  const key = c.req.header("X-API-Key");
  if (!key || key !== c.env.API_KEY) {
    return c.json({ error: "Unauthorized" }, 401);
  }
  return next();
}

app.get("/health", (c) => c.json({ status: "ok", service: "bask-marketplace", version: "0.1.0" }));

app.route("/orders", ordersRouter);
app.route("/tokens", tokensRouter);
app.route("/settlements", settlementsRouter);

// Fallthrough
app.notFound((c) => c.json({ error: "Not found" }, 404));
app.onError((err, c) => {
  console.error(err);
  return c.json({ error: "Internal server error" }, 500);
});

// Scheduled handler: expire orders + update TWAP
async function scheduled(event: ScheduledEvent, env: Env, ctx: ExecutionContext) {
  ctx.waitUntil(expireStaleOrders(env));
  ctx.waitUntil(updateTwap(env));
}

async function expireStaleOrders(env: Env) {
  const now = Math.floor(Date.now() / 1000);
  await env.DB.prepare(
    "UPDATE orders SET status = 'expired', updated_at = ? WHERE status = 'open' AND deadline < ?"
  )
    .bind(now, now)
    .run();
}

async function updateTwap(env: Env) {
  // Calculate 30-day TWAP for each active token market
  const thirtyDaysAgo = Math.floor(Date.now() / 1000) - 30 * 24 * 3600;
  const filled = await env.DB.prepare(
    `SELECT from_token_id as tokenId,
            AVG(price_usdc_per_kwh) as twap
     FROM orders
     WHERE status = 'filled' AND created_at > ?
     GROUP BY from_token_id`
  )
    .bind(thirtyDaysAgo)
    .all<{ tokenId: string; twap: number }>();

  const now = Math.floor(Date.now() / 1000);
  for (const row of filled.results) {
    await env.DB.prepare(
      "INSERT OR REPLACE INTO twap (token_id, timestamp, price_usdc_per_kwh) VALUES (?, ?, ?)"
    )
      .bind(row.tokenId, now, row.twap)
      .run();
  }
}

export default {
  fetch: app.fetch,
  scheduled,
};
