import { defineConfig } from "vite";

export default defineConfig({
  define: { 'process.env.NODE_ENV': JSON.stringify('production') },
  build: {
    outDir: "../static/trailhatch/frontend",
    emptyOutDir: true,
    lib: {entry: "src/planner.tsx", formats: ["es"], fileName: () => "planner.js"},
  },
});
