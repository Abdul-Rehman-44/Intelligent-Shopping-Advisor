"use client";

import { useCallback, useEffect, useMemo, useRef, useState, type ChangeEvent, type KeyboardEvent } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { ArrowRight, Bolt, Clock3, Cloud, Globe2, ShieldCheck, Sparkles } from "lucide-react";
import type { ApiResponse, MetricsResponse } from "../lib/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8001";
const MAX_RESULTS_CAP = 100;

const PLATFORM_ICONS: Record<string, string> = {
  Amazon: "https://www.google.com/s2/favicons?domain=amazon.com",
  eBay: "https://www.google.com/s2/favicons?domain=ebay.com",
  Walmart: "https://www.google.com/s2/favicons?domain=walmart.com",
  Daraz: "/images/logo-daraz.svg",
  Jumia: "/images/logo-jumia.svg",
  Flipkart: "/images/logo-flipkart.svg",
  AliExpress: "https://www.google.com/s2/favicons?domain=aliexpress.com",
  Etsy: "https://www.google.com/s2/favicons?domain=etsy.com",
  "Global-Meta": "/images/product.svg",
};

function formatCurrency(price: number, currency?: string) {
  const normalized = String(currency || "USD").trim().toUpperCase();
  const code = normalized === "$" ? "USD" : normalized;
  const symbol = code === "USD" ? "$" : code;
  return `${symbol} ${price.toLocaleString("en-US", {
    minimumFractionDigits: price < 1000 ? 2 : 0,
    maximumFractionDigits: 2,
  })}`;
}

function getImageForProduct(product: { platform?: string; image_url?: string; category?: string }) {
  // Use actual product image if available
  if (product.image_url && product.image_url.startsWith("http")) {
    return product.image_url;
  }
  
  // Fallback to platform icons
  const platform = product.platform?.toLowerCase() || "";
  if (platform.includes("amazon")) return "https://www.google.com/s2/favicons?domain=amazon.com";
  if (platform.includes("walmart")) return "https://www.google.com/s2/favicons?domain=walmart.com";
  if (platform.includes("aliexpress")) return "https://www.google.com/s2/favicons?domain=aliexpress.com";
  if (platform.includes("ebay")) return "https://www.google.com/s2/favicons?domain=ebay.com";
  if (platform.includes("etsy")) return "https://www.google.com/s2/favicons?domain=etsy.com";
  if (platform.includes("flipkart")) return "https://www.google.com/s2/favicons?domain=flipkart.com";
  if (platform.includes("daraz")) return "https://www.google.com/s2/favicons?domain=daraz.pk";
  if (platform.includes("jumia")) return "https://www.google.com/s2/favicons?domain=jumia.com";
  return "/images/product.svg";
}

export default function Page() {
  const [query, setQuery] = useState("");
  const [maxResults, setMaxResults] = useState(10);
  const [sortBy, setSortBy] = useState<"score" | "price_asc" | "price_desc" | "rating">("score");
  const [platformFilter, setPlatformFilter] = useState("all");
  const [minPrice, setMinPrice] = useState<number | "">("");
  const [maxPrice, setMaxPrice] = useState<number | "">("");
  const [brandFilter, setBrandFilter] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("");
  const [hasDiscount, setHasDiscount] = useState(false);
  const [shippingSpeed, setShippingSpeed] = useState<number | "">("");
  const [sellerReliability, setSellerReliability] = useState<number | "">("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [data, setData] = useState<ApiResponse | null>(null);
  const [metrics, setMetrics] = useState<MetricsResponse | null>(null);
  const [suggestions, setSuggestions] = useState<string[]>([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const abortControllerRef = useRef<AbortController | null>(null);
  const searchAbortControllerRef = useRef<AbortController | null>(null);

  useEffect(() => {
    if (!query.trim()) {
      setSuggestions([]);
      return;
    }

    abortControllerRef.current?.abort();
    const controller = new AbortController();
    abortControllerRef.current = controller;

    const timeout = window.setTimeout(async () => {
      try {
        const response = await fetch(`${API_BASE}/suggestions?q=${encodeURIComponent(query)}`, {
          signal: controller.signal,
        });
        if (response.ok) {
          const json = await response.json();
          setSuggestions(Array.isArray(json.suggestions) ? json.suggestions : []);
        }
      } catch (err) {
        if (err instanceof DOMException && err.name === "AbortError") return;
      }
    }, 180);

    return () => {
      window.clearTimeout(timeout);
      controller.abort();
    };
  }, [query]);

  useEffect(() => {
    fetch(`${API_BASE}/metrics`)
      .then((res) => (res.ok ? res.json() : null))
      .then((payload) => {
        if (payload) setMetrics(payload as MetricsResponse);
      })
      .catch(() => undefined);
  }, []);

  const onSubmit = useCallback(async () => {
    if (!query.trim()) {
      setError("Please enter a product or search intent.");
      return;
    }

    setLoading(true);
    setError(null);
    setData(null);

    const capped = Math.min(Math.max(1, maxResults), MAX_RESULTS_CAP);
    const filters: Record<string, unknown> = {};

    if (minPrice !== "" && minPrice >= 0) filters.min_price = minPrice;
    if (maxPrice !== "" && maxPrice >= 0) filters.max_price = maxPrice;
    if (brandFilter.trim()) filters.brands = brandFilter.split(",").map((item) => item.trim()).filter(Boolean);
    if (categoryFilter.trim()) filters.categories = categoryFilter.split(",").map((item) => item.trim()).filter(Boolean);
    if (hasDiscount) filters.has_discount = true;
    if (shippingSpeed !== "" && shippingSpeed >= 0) filters.shipping_speed = shippingSpeed;
    if (sellerReliability !== "" && sellerReliability >= 0) filters.seller_reliability = sellerReliability;

    const controller = new AbortController();
    searchAbortControllerRef.current = controller;

    try {
      const start = performance.now();
      const response = await fetch(`${API_BASE}/recommend`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query, max_results: capped, filters }),
        signal: controller.signal,
      });
      if (!response.ok) {
        const payload = await response.json().catch(() => ({}));
        throw new Error(payload.detail ? String(payload.detail) : `Request failed ${response.status}`);
      }
      const payload = (await response.json()) as ApiResponse;
      setData(payload);
      setError(null);
      const result = await fetch(`${API_BASE}/metrics`);
      if (result.ok) setMetrics((await result.json()) as MetricsResponse);
      const elapsed = Math.round(performance.now() - start);
      if (elapsed > 0) setError((prev) => prev); // keep any current error, else none
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") {
        setError("The search was canceled. Please try again.");
      } else {
        setError(err instanceof Error ? err.message : "Unknown error occurred.");
      }
    } finally {
      setLoading(false);
      searchAbortControllerRef.current = null;
    }
  }, [API_BASE, brandFilter, categoryFilter, hasDiscount, maxPrice, maxResults, minPrice, query, sellerReliability, shippingSpeed]);

  const handleKeyDown = useCallback((event: KeyboardEvent<HTMLInputElement>) => {
    if (event.key === "Enter") onSubmit();
  }, [onSubmit]);

  const filteredRecommendations = useMemo(() => {
    if (!data) return [];
    const items = data.recommendations.slice();
    if (platformFilter !== "all") {
      return items.filter((item) => item.product.platform === platformFilter);
    }
    return items;
  }, [data, platformFilter]);

  const sortedRecommendations = useMemo(() => {
    if (!filteredRecommendations.length) return [];
    return [...filteredRecommendations].sort((a, b) => {
      if (sortBy === "price_asc") return a.product.price - b.product.price;
      if (sortBy === "price_desc") return b.product.price - a.product.price;
      if (sortBy === "rating") return b.product.rating - a.product.rating;
      return b.score - a.score;
    });
  }, [filteredRecommendations, sortBy]);

  const platforms = useMemo(() => {
    if (!data) return ["all"];
    const list = Array.from(new Set(data.recommendations.map((item) => item.product.platform)));
    return ["all", ...list];
  }, [data]);

  const quickSearches = [
    "wireless earbuds",
    "gaming laptop under 1500",
    "budget phone with great camera",
    "home office monitor",
    "smartwatch for fitness",
  ];

  return (
    <div className="siteShell">
      <div className="ambientGlow" aria-hidden="true" />
      <main className="pageContainer">
        <header className="hero">
          <div className="heroBadge"><Sparkles size={14} /> Live shopping intelligence</div>
          <h1>ShopIQ</h1>
          <p className="heroSubtitle">
            A modern shopping advisor with live scraping, AI ranking, and cross-platform recommendation ranking.
          </p>
        </header>

        <motion.section
          className="searchCard"
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, ease: "easeOut" }}
        >
          <div className="cardHeader">
            <div>
              <p className="eyebrow">Search engine</p>
              <h2>Ask for any product and compare live results instantly.</h2>
            </div>
            <div className="statusPill"><Cloud size={14} /> Live scraping enabled</div>
          </div>

          <div className="searchGrid">
            <label className="fieldGroup">
              <span>Search query</span>
              <div className="inputWithChip">
                <input
                  value={query}
                  onChange={(event: ChangeEvent<HTMLInputElement>) => {
                    setQuery(event.target.value);
                    setShowSuggestions(true);
                  }}
                  onFocus={() => setShowSuggestions(true)}
                  onBlur={() => window.setTimeout(() => setShowSuggestions(false), 180)}
                  onKeyDown={handleKeyDown}
                  placeholder="Type e.g. best noise cancelling headphones"
                />
                <span className="smallChip">AI + live data</span>
              </div>
              <AnimatePresence>
                {showSuggestions && suggestions.length > 0 && (
                  <motion.ul
                    className="suggestionsList"
                    initial={{ opacity: 0, y: -6 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -6 }}
                    transition={{ duration: 0.18 }}
                  >
                    {suggestions.map((suggestion, idx) => (
                      <li
                        key={suggestion + idx}
                        onMouseDown={(event) => {
                          event.preventDefault();
                          setQuery(suggestion);
                          setShowSuggestions(false);
                        }}
                      >
                        {suggestion}
                      </li>
                    ))}
                  </motion.ul>
                )}
              </AnimatePresence>
            </label>

            <label className="fieldGroup">
              <span>Result limit</span>
              <input
                type="number"
                min={1}
                max={MAX_RESULTS_CAP}
                value={maxResults}
                onChange={(event) => setMaxResults(Number(event.target.value))}
              />
              <span className="fieldHint">Up to {MAX_RESULTS_CAP} results</span>
            </label>

            <button type="button" className="primaryBtn" onClick={onSubmit} disabled={loading}>
              {loading ? "Searching�" : "Search now"}
            </button>
          </div>

          <div className="filterGrid">
            <label className="fieldGroup small">
              <span>Min price</span>
              <input
                type="number"
                value={minPrice}
                onChange={(event) => setMinPrice(event.target.value === "" ? "" : Number(event.target.value))}
                placeholder="Any"
              />
            </label>
            <label className="fieldGroup small">
              <span>Max price</span>
              <input
                type="number"
                value={maxPrice}
                onChange={(event) => setMaxPrice(event.target.value === "" ? "" : Number(event.target.value))}
                placeholder="Any"
              />
            </label>
            <label className="fieldGroup small">
              <span>Brand</span>
              <input
                value={brandFilter}
                onChange={(event) => setBrandFilter(event.target.value)}
                placeholder="Optional"
              />
            </label>
            <label className="fieldGroup small">
              <span>Category</span>
              <input
                value={categoryFilter}
                onChange={(event) => setCategoryFilter(event.target.value)}
                placeholder="Optional"
              />
            </label>
            <label className="fieldGroup checkGroup">
              <input type="checkbox" checked={hasDiscount} onChange={(event) => setHasDiscount(event.target.checked)} />
              <span>Has discount</span>
            </label>
            <label className="fieldGroup small">
              <span>Seller rating</span>
              <input
                type="number"
                min={0}
                max={5}
                step={0.1}
                value={sellerReliability}
                onChange={(event) => setSellerReliability(event.target.value === "" ? "" : Number(event.target.value))}
                placeholder="Any"
              />
            </label>
          </div>

          {!query && !data && (
            <div className="hintChips">
              {quickSearches.map((item) => (
                <button key={item} type="button" className="pillBtn" onClick={() => setQuery(item)}>
                  {item}
                </button>
              ))}
            </div>
          )}

          {error && (
            <div className="feedbackBanner">
              <div>
                <strong>Search issue:</strong> {error}
              </div>
              <div className="bannerHint">If the server is offline, start the backend or set the correct NEXT_PUBLIC_API_URL.</div>
            </div>
          )}
        </motion.section>

        {metrics && (
          <section className="statsRow">
            <div className="statCard">
              <span className="statIcon"><Bolt size={18} /></span>
              <span className="statValue">{metrics.total_queries}</span>
              <span className="statLabel">Queries served</span>
            </div>
            <div className="statCard">
              <span className="statIcon"><Clock3 size={18} /></span>
              <span className="statValue">{(metrics.avg_latency_ms / 1000).toFixed(2)}s</span>
              <span className="statLabel">Average latency</span>
            </div>
            <div className="statCard">
              <span className="statIcon"><Globe2 size={18} /></span>
              <span className="statValue">{platforms.length - 1}</span>
              <span className="statLabel">Active platforms</span>
            </div>
            <div className="statCard">
              <span className="statIcon"><ShieldCheck size={18} /></span>
              <span className="statValue">{metrics.avg_returned_count.toFixed(0)}</span>
              <span className="statLabel">Average results</span>
            </div>
          </section>
        )}

        {data && (
          <section className="toolbarRow">
            <label className="toolbarInput">
              Sort by
              <select value={sortBy} onChange={(event) => setSortBy(event.target.value as any)}>
                <option value="score">Best score</option>
                <option value="rating">Rating</option>
                <option value="price_asc">Price low ? high</option>
                <option value="price_desc">Price high ? low</option>
              </select>
            </label>
            <label className="toolbarInput">
              Platform
              <select value={platformFilter} onChange={(event) => setPlatformFilter(event.target.value)}>
                {platforms.map((platform) => (
                  <option key={platform} value={platform}>
                    {platform === "all" ? "All platforms" : platform}
                  </option>
                ))}
              </select>
            </label>
            <div className="toolbarStatus">
              {sortedRecommendations.length} result{sortedRecommendations.length !== 1 ? "s" : ""}
            </div>
          </section>
        )}

        <section className="resultGrid">
          <AnimatePresence mode="wait">
            {sortedRecommendations.length ? (
              sortedRecommendations.map((item) => {
                const hasUrl = item.product.url?.startsWith("http");
                const imageUrl = getImageForProduct(item.product);
                return (
                  <motion.article
                    key={item.product.id}
                    className="productCard"
                    initial={{ opacity: 0, y: 18 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: 18 }}
                    transition={{ duration: 0.28 }}
                  >
                    <div className="productMedia">
                      <img src={imageUrl} alt={item.product.title} loading="lazy" />
                    </div>
                    <div className="productInfo">
                      <div className="productTop">
                        <span className="productCategory">{item.product.category || "General"}</span>
                        <span className="priceBadge">{formatCurrency(item.product.price || 0, item.product.currency)}</span>
                      </div>
                      <h3>{item.product.title}</h3>
                      <p className="productExcerpt">{item.product.review_excerpt || "Live marketplace recommendation with score and reasons."}</p>
                      <div className="badgesRow">
                        <span className="pill platformBadge">
                          <img
                            src={PLATFORM_ICONS[item.product.platform] || "/images/product.svg"}
                            alt={`${item.product.platform} logo`}
                            width={18}
                            height={18}
                          />
                          {item.product.platform}
                        </span>
                        <span className="pill">⭐ {item.product.rating.toFixed(1)}</span>
                        {item.product.discount_percentage ? <span className="pill success">{item.product.discount_percentage}% off</span> : null}
                      </div>
                      <div className="reasonList">
                        <strong>Why this pick</strong>
                        <ul>
                          {item.reasons.slice(0, 3).map((reason, idx) => (
                            <li key={idx}>{reason}</li>
                          ))}
                        </ul>
                      </div>
                      {hasUrl ? (
                        <a className="linkButton" href={item.product.url} target="_blank" rel="noreferrer">
                          View listing <ArrowRight size={16} />
                        </a>
                      ) : (
                        <span className="linkButton disabled">No direct listing</span>
                      )}
                    </div>
                  </motion.article>
                );
              })
            ) : data ? (
              <div className="emptyState">
                <h3>No live recommendations found</h3>
                <p>Try a broader search query, remove strict filters, or restart the backend scraper.</p>
              </div>
            ) : null}
          </AnimatePresence>
        </section>

        <footer className="pageFooter">
          <span>Live product search with real marketplace scraping.</span>
          <span>Ensure the backend API is running at {API_BASE}.</span>
        </footer>
      </main>
    </div>
  );
}
