import { writable } from 'svelte/store';
import { browser } from '$app/environment';

function createUserStore() {
	const stored = browser ? localStorage.getItem('classroom_user') : null;
	const initial: App.User | null = stored ? JSON.parse(stored) : null;
	const { subscribe, set } = writable<App.User | null>(initial);

	return {
		subscribe,
		set: (user: App.User | null) => {
			if (browser) {
				if (user) {
					localStorage.setItem('classroom_user', JSON.stringify(user));
				} else {
					localStorage.removeItem('classroom_user');
				}
			}
			set(user);
		},
	};
}

function createTokenStore() {
	const stored = browser ? localStorage.getItem('classroom_token') : null;
	const { subscribe, set } = writable<string | null>(stored);

	return {
		subscribe,
		set: (token: string | null) => {
			if (browser) {
				if (token) {
					localStorage.setItem('classroom_token', token);
				} else {
					localStorage.removeItem('classroom_token');
				}
			}
			set(token);
		},
	};
}

export const user = createUserStore();
export const token = createTokenStore();

export function logout() {
	user.set(null);
	token.set(null);
}
