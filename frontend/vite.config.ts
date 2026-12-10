import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import type { IncomingMessage, ServerResponse } from 'node:http';
import { defineConfig, type Plugin } from 'vite';
import react from '@vitejs/plugin-react';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

/**
 * Read-only Vite middleware that serves the repository's regenerated
 * experimental result artifacts (`../results/*`) at `/results/*` during
 * dev and preview without duplicating tracked JSON/CSV files.
 */
function serveRepoResultsPlugin(): Plugin {
  const resultsRoot = path.resolve(__dirname, '../results');

  const handler = (req: IncomingMessage, res: ServerResponse, next: () => void) => {
    if (!req.url || !req.url.startsWith('/results/')) {
      return next();
    }
    const relPath = decodeURIComponent(req.url.replace(/^\/results\//, '').split('?')[0]);
    const targetPath = path.resolve(resultsRoot, relPath);

    // Prevent path traversal outside ../results
    if (!targetPath.startsWith(resultsRoot + path.sep) && targetPath !== resultsRoot) {
      res.statusCode = 403;
      res.end('Forbidden');
      return;
    }

    if (!fs.existsSync(targetPath) || !fs.statSync(targetPath).isFile()) {
      res.statusCode = 404;
      res.end('Not Found');
      return;
    }

    const ext = path.extname(targetPath).toLowerCase();
    res.setHeader(
      'Content-Type',
      ext === '.json' ? 'application/json; charset=utf-8' : ext === '.csv' ? 'text/csv; charset=utf-8' : 'text/plain; charset=utf-8',
    );
    fs.createReadStream(targetPath).pipe(res);
  };

  return {
    name: 'serve-repo-results',
    configureServer(server) {
      server.middlewares.use(handler);
    },
    configurePreviewServer(server) {
      server.middlewares.use(handler);
    },
  };
}

export default defineConfig({
  plugins: [react(), serveRepoResultsPlugin()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
    fs: {
      allow: [path.resolve(__dirname, '..')],
    },
  },
});
