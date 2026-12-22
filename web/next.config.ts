import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // onnxruntime-web is loaded lazily in the browser only (photo tab).
  serverExternalPackages: ["onnxruntime-web"],
  turbopack: {},
};

export default nextConfig;
