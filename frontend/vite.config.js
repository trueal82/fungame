import { defineConfig } from 'vite';
import { svelte } from '@sveltejs/vite-plugin-svelte';

export default defineConfig({
  plugins: [svelte()],
  server: {
    host: true,
    port: 3000,
    hmr: {
      protocol: 'ws', // Use WebSocket for HMR
      host: 'localhost',
    },
  },
});
