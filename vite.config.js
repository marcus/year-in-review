import react from '@vitejs/plugin-react'
import fs from 'fs'
import path from 'path'

// Plugin to automatically fall back to .example.json if the real file is missing
const dataFallback = () => {
  return {
    name: 'data-fallback',
    resolveId(source, importer) {
      if (source.endsWith('.json') && (source.includes('/data/') || source.includes('../data/'))) {
        const resolvedPath = path.resolve(path.dirname(importer), source)
        if (!fs.existsSync(resolvedPath)) {
          const examplePath = resolvedPath.replace('.json', '.example.json')
          if (fs.existsSync(examplePath)) {
            return examplePath
          }
        }
      }
      return null
    }
  }
}

export default defineConfig({
  plugins: [react(), dataFallback()],
})
