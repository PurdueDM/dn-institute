import { Hono } from "hono";
import { Env, TokenMetadata } from "../types";

export const tokensRouter = new Hono<{ Bindings: Env }>();

const TIER_NAMES: Record<number, string> = {
  0: "MCS (500kW)",
  1: "Rapid DC (150kW)",
  2: "Level 2 (22kW)",
  3: "Data Center Rack",
};

function decodeTokenId(tokenId: string): { siteId: number; tierId: number; vintageYear: number } {
  const id = BigInt(tokenId);
  const siteId = Number(id >> 32n);
  const tierId = Number((id >> 16n) & 0xffffn);
  const vintageYear = Number(id & 0xffffn);
  return { siteId, tierId, vintageYear };
}

// GET /tokens — All active token markets with TWAP prices
tokensRouter.get("/", async (c) => {
  const result = await c.env.DB.prepare(
    `SELECT t.token_id, t.price_usdc_per_kwh as twap, t.timestamp,
            COUNT(o.order_id) as open_orders
     FROM twap t
     LEFT JOIN orders o ON o.from_token_id = t.token_id AND o.status = 'open'
     WHERE t.timestamp = (SELECT MAX(t2.timestamp) FROM twap t2 WHERE t2.token_id = t.token_id)
     GROUP BY t.token_id`
  ).all<{ token_id: string; twap: number; timestamp: number; open_orders: number }>();

  const tokens = result.results.map((row) => {
    const { siteId, tierId, vintageYear } = decodeTokenId(row.token_id);
    return {
      tokenId: row.token_id,
      siteId,
      tierId,
      vintageYear,
      tierName: TIER_NAMES[tierId] ?? `Tier ${tierId}`,
      twapUsdcPerKwh: row.twap,
      openOrders: row.open_orders,
      lastUpdated: row.timestamp,
    };
  });

  return c.json({ tokens, count: tokens.length });
});

// GET /tokens/:tokenId — Single token market details
tokensRouter.get("/:tokenId", async (c) => {
  const tokenId = c.req.param("tokenId");
  const { siteId, tierId, vintageYear } = decodeTokenId(tokenId);

  // Get TWAP
  const twapRow = await c.env.DB.prepare(
    "SELECT price_usdc_per_kwh FROM twap WHERE token_id = ? ORDER BY timestamp DESC LIMIT 1"
  )
    .bind(tokenId)
    .first<{ price_usdc_per_kwh: number }>();

  // Get open order book depth
  const buySide = await c.env.DB.prepare(
    "SELECT COUNT(*) as count, SUM(CAST(from_amount AS REAL)) as total_kwh FROM orders WHERE from_token_id = ? AND status = 'open'"
  )
    .bind(tokenId)
    .first<{ count: number; total_kwh: number }>();

  // Get 24h volume
  const oneDayAgo = Math.floor(Date.now() / 1000) - 86400;
  const volume = await c.env.DB.prepare(
    "SELECT SUM(CAST(from_amount AS REAL)) as volume FROM orders WHERE from_token_id = ? AND status = 'filled' AND updated_at > ?"
  )
    .bind(tokenId, oneDayAgo)
    .first<{ volume: number }>();

  const metadata: TokenMetadata = {
    tokenId,
    siteId,
    tierId,
    vintageYear,
    siteName: `Bask Site ${siteId.toString().padStart(4, "0")}`,
    tierName: TIER_NAMES[tierId] ?? `Tier ${tierId}`,
    currentTwapUsdcPerKwh: twapRow?.price_usdc_per_kwh ?? 0,
    totalSupply: "0",  // fetched from on-chain in production
  };

  return c.json({
    ...metadata,
    orderBook: {
      openOrders: buySide?.count ?? 0,
      totalKwhAvailable: buySide?.total_kwh ?? 0,
    },
    volume24hKwh: volume?.volume ?? 0,
  });
});
