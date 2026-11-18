import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv } from "vite";

function requiredEnv(env: Record<string, string>, name: string): string {
  const value = env[name];
  if (!value) {
    throw new Error(`Missing required environment variable: ${name}`);
  }
  return value;
}

export default defineConfig(({ command, mode }) => {
  const env = loadEnv(mode, process.cwd(), "");

  if (command !== "serve") {
    return { plugins: [react(), tailwindcss()] };
  }

  const apiBase = requiredEnv(env, "VITE_API_BASE_URL");

  return {
    plugins: [react(), tailwindcss()],
    server: {
      proxy: {
        [apiBase]: {
          target: requiredEnv(env, "DEV_API_PROXY_TARGET"),
          changeOrigin: true,
          rewrite: (path: string) => path.slice(apiBase.length),
        },
      },
    },
  };
});
