import type { NextConfig } from "next";

// Retire la ou les barres obliques finales : sinon le proxy fabrique
// des adresses en « // » et l'hébergeur répond par une redirection en boucle.
const API_URL = (process.env.API_URL ?? "http://localhost:8000").replace(/\/+$/, "");

const nextConfig: NextConfig = {
  cacheComponents: true,
  partialPrefetching: true,
  transpilePackages: ['@dietetic_master/design-system'],
  skipTrailingSlashRedirect: true,
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },

  async rewrites() {
    return [
      { source: '/api/:path*/', destination: `${API_URL}/api/:path*/` },
      { source: '/api/:path*', destination: `${API_URL}/api/:path*` },
    ];
  },
};

export default nextConfig;
