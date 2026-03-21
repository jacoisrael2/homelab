/** @type {import('next').NextConfig} */
const nextConfig = {
  // output: 'standalone' generates a minimal self-contained build.
  // The Docker image copies only .next/standalone — no node_modules needed.
  // This cuts the final Docker image size by ~60%.
  output: 'standalone',
}

module.exports = nextConfig
