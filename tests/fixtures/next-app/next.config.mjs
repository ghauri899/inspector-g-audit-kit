export default {
  productionBrowserSourceMaps: true,
  images: { remotePatterns: [{ hostname: '**' }], dangerouslyAllowLocalIP: true },
  async rewrites() { return [{ source: '/proxy/:path*', destination: 'https://:path*' }] },
  typescript: { ignoreBuildErrors: true },
}
