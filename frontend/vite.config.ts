import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig, loadEnv } from 'vite';

export default defineConfig(({ mode }) => {
	const env = loadEnv(mode, process.cwd(), '');

	return {
		plugins: [sveltekit()],
		server: {
			proxy: {
				'/api': {
					target: env.BACKEND_URL || 'http://backend:5000',
					changeOrigin: true
				}
			}
		}
	};
});
