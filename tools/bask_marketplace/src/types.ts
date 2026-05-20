/**
 * Shared types for the Bask Marketplace Cloudflare Worker.
 */

export type Env = {
  DB: D1Database;
  ORDER_ARCHIVE: R2Bucket;
  API_KEY: string;
  POLYGON_RPC_URL: string;
  MARKETPLACE_CONTRACT: string;
  POWER_TOKEN_CONTRACT: string;
  REGISTRY_CONTRACT: string;
};

export type OrderSide = "sell" | "buy";
export type OrderStatus = "open" | "matched" | "filled" | "cancelled" | "expired";

export interface Order {
  orderId: string;
  seller: string;          // Ethereum address
  buyer: string | null;    // null until matched
  fromTokenId: string;     // uint256 as string
  toTokenId: string;       // uint256 as string (0x0 for USDC purchase)
  fromAmount: string;      // kWh as string
  toAmount: string;        // kWh as string
  priceUsdcPerKwh: number; // USDC × 10^6 per kWh
  status: OrderStatus;
  deadline: number;        // unix timestamp
  createdAt: number;
  updatedAt: number;
  // EIP-712 signatures added after matching
  sellerSig?: string;
  buyerSig?: string;
  settlementTxHash?: string;
}

export interface TokenMetadata {
  tokenId: string;
  siteId: number;
  tierId: number;
  vintageYear: number;
  siteName: string;
  tierName: string;
  currentTwapUsdcPerKwh: number;
  totalSupply: string;
}

export interface MatchResult {
  orderId: string;
  matchedOrderId: string;
  fromAmount: string;
  toAmount: string;
  executionPrice: number;
}

export interface TwapEntry {
  tokenId: string;
  timestamp: number;
  priceUsdcPerKwh: number;
}
