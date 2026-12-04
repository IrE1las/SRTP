import { fileURLToPath, URL } from 'node:url'
import { execFileSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { readdirSync, readFileSync, statSync } from 'node:fs'

import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vite'

const repository = fileURLToPath(new URL('../../', import.meta.url))
const buildInputs = [
  'framework/frontend/index.html', 'framework/frontend/package.json', 'framework/frontend/package-lock.json',
  'framework/frontend/vite.config.js', 'framework/frontend/src', 'framework/frontend/public',
  'ai_design/station', 'pictures',
]

function inputFiles(relative) {
  const url = new URL(relative, new URL('../../', import.meta.url))
  if (statSync(url).isFile()) return [relative]
  return readdirSync(url).flatMap(name => inputFiles(`${relative}/${name}`))
}

function buildProvenance() {
  return {
    name: 'srtp-build-provenance',
    apply: 'build',
    generateBundle() {
      let gitHead = null
      try {
        gitHead = execFileSync('git', ['rev-parse', 'HEAD'], { cwd: repository, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], windowsHide: true }).trim()
      } catch {
        // Source snapshots can still build locally. ECS checks the source revision.
      }
      const inputs = buildInputs.flatMap(inputFiles).sort().map(path => [
        path, createHash('sha256').update(readFileSync(new URL(path, new URL('../../', import.meta.url)))).digest('hex'),
      ])
      this.emitFile({ type: 'asset', fileName: '.vite/srtp-build.json', source: JSON.stringify({ git_head: gitHead, inputs }) })
    },
  }
}

export default defineConfig({
  plugins: [vue(), buildProvenance()],
  build: { manifest: true },
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: `http://127.0.0.1:${process.env.SRTP_LOCAL_BACKEND_PORT || 8000}`,
        changeOrigin: true,
      },
    },
  },
})
