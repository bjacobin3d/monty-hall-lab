// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: '2024-11-01',
  devtools: { enabled: true },

  modules: [
    '@nuxt/ui',
    '@nuxt/eslint',
  ],

  // API proxy configuration for development
  nitro: {
    devProxy: {
      '/api/health': {
        target: 'http://localhost:8000/api/health',
        changeOrigin: true,
      },
      '/api/simulate': {
        target: 'http://localhost:8000/api/simulate',
        changeOrigin: true,
      },
      '/api/ml': {
        target: 'http://localhost:8000/api/ml',
        changeOrigin: true,
      },
    },
  },

  // Route rules for production
  routeRules: {
    '/api/health': {
      proxy: 'http://localhost:8000/api/health',
    },
    '/api/simulate': {
      proxy: 'http://localhost:8000/api/simulate',
    },
    '/api/ml/**': {
      proxy: 'http://localhost:8000/api/ml/**',
    },
  },

  // Color mode configuration
  colorMode: {
    preference: 'dark',
    fallback: 'dark',
  },

  // App configuration
  app: {
    head: {
      title: 'Monty Hall Lab',
      meta: [
        { charset: 'utf-8' },
        { name: 'viewport', content: 'width=device-width, initial-scale=1' },
        { name: 'description', content: 'Interactive Monty Hall problem simulation with ML' },
      ],
      link: [
        { rel: 'preconnect', href: 'https://fonts.googleapis.com' },
        { rel: 'preconnect', href: 'https://fonts.gstatic.com', crossorigin: '' },
        {
          rel: 'stylesheet',
          href: 'https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap',
        },
      ],
    },
  },

  // TypeScript configuration
  typescript: {
    strict: true,
    typeCheck: false, // Disabled for dev - run `pnpm typecheck` manually
  },
})
