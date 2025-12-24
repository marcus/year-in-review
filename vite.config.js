import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import fs from 'fs'
import path from 'path'

// Plugin to automatically fall back to .example.json if the real file is missing or empty
const dataFallback = () => {
  return {
    name: 'data-fallback',
    resolveId(source, importer) {
      if (source.endsWith('.json') && (source.includes('/data/') || source.includes('../data/'))) {
        const resolvedPath = path.resolve(path.dirname(importer), source)
        const examplePath = resolvedPath.replace('.json', '.example.json')

        // Fall back if file doesn't exist
        if (!fs.existsSync(resolvedPath)) {
          if (fs.existsSync(examplePath)) {
            return examplePath
          }
        }
        // Fall back if file exists but is empty/has no data
        else if (fs.existsSync(examplePath)) {
          try {
            const content = JSON.parse(fs.readFileSync(resolvedPath, 'utf-8'))
            // For images.json: check if images array is empty
            if (content.images && Array.isArray(content.images) && content.images.length === 0) {
              return examplePath
            }
          } catch (e) {
            // If parsing fails, don't fallback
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
