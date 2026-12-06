import type { MetadataRoute } from "next";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "SaathiTrain",
    short_name: "SaathiTrain",
    description: "Training and practice for community mental-health workers (demo).",
    start_url: "/learn",
    display: "standalone",
    background_color: "#faf7f2",
    theme_color: "#0f766e",
    icons: [
      { src: "/icon-192.png", sizes: "192x192", type: "image/png" },
      { src: "/icon-512.png", sizes: "512x512", type: "image/png" },
    ],
  };
}
