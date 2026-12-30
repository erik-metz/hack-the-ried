import type { MetadataRoute } from "next";
import { siteOrigin } from "@/lib/siteOrigin";

export default function robots(): MetadataRoute.Robots {
  return {
    rules: {
      userAgent: "*",
      allow: "/",
      // /qr/ zählt Scans; Crawler sollen die Statistik nicht verfälschen.
      disallow: ["/admin$", "/admin/", "/api/", "/qr/"],
    },
    sitemap: new URL("/sitemap.xml", siteOrigin).href,
  };
}
