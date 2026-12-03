import type { NextConfig } from "next";

// Where FastAPI runs. The browser never calls it directly: it calls /api/... on this
// Next.js server, which forwards the request. Same origin, so the session cookie just works.
const apiUrl = process.env.API_URL ?? "http://localhost:8000";

const nextConfig: NextConfig = {
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${apiUrl}/:path*` }];
  },
};

export default nextConfig;
