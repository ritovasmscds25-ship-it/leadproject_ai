export default {
  poweredByHeader: false,
  async rewrites() {
    return process.env.NODE_ENV === "development"
      ? [
          {
            source: "/api/pilot",
            destination: "http://127.0.0.1:8010/api/pilot",
          },
        ]
      : [];
  },
};
