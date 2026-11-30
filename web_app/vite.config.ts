import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import https from "node:https";
import { createLogger, defineConfig, loadEnv } from "vite";

function requiredEnv(env: Record<string, string>, name: string): string {
  const value = env[name];
  if (!value) {
    throw new Error(`Missing required environment variable: ${name}`);
  }
  return value;
}

const tmdbAgent = new https.Agent({
  keepAlive: true,
  maxSockets: 8,
  timeout: 4_000,
});

const logger = createLogger();
const logError = logger.error.bind(logger);
logger.error = (message, options) => {
  if (
    message.includes("http proxy error: /t/p/") &&
    message.includes("socket hang up")
  ) {
    return;
  }
  logError(message, options);
};

export default defineConfig(({ command, mode }) => {
  const env = loadEnv(mode, process.cwd(), "");

  if (command !== "serve") {
    return { plugins: [react(), tailwindcss()] };
  }

  const apiBase = requiredEnv(env, "VITE_API_BASE_URL");
  const tmdbBase = requiredEnv(env, "VITE_TMDB_IMAGE_BASE_URL");

  return {
    plugins: [react(), tailwindcss()],
    customLogger: logger,
    server: {
      proxy: {
        [apiBase]: {
          target: requiredEnv(env, "DEV_API_PROXY_TARGET"),
          changeOrigin: true,
          rewrite: (path: string) => path.slice(apiBase.length),
        },
        [tmdbBase]: {
          target: "https://image.tmdb.org",
          changeOrigin: true,
          agent: tmdbAgent,
          proxyTimeout: 15_000,
          rewrite: (path: string) => `/t/p${path.slice(tmdbBase.length)}`,
        },
      },
    },
  };
});
