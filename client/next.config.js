/** @type {import('next').NextConfig} */
const nextConfig = {
  async redirects() {
    return [
      { source: '/privacy', destination: 'https://rsrch.space/engblogs/privacy', permanent: true },
      { source: '/support', destination: 'https://rsrch.space/engblogs/support', permanent: true },
      { source: '/:path*', destination: 'https://rsrch.space/engblogs', permanent: true },
    ];
  },
  eslint: { ignoreDuringBuilds: true },
};
module.exports = nextConfig;
