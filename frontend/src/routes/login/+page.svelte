<script lang="ts">
	import { authApi } from '$lib/api';
	import { user, token } from '$lib/stores';
	import { goto } from '$app/navigation';

	let email = $state('');
	let password = $state('');
	let error = $state('');
	let loading = $state(false);

	async function handleLogin(e: Event) {
		e.preventDefault();
		error = '';
		loading = true;

		try {
			const res = await authApi.login({ email, password });
			user.set(res.user);
			token.set(res.access_token);
			goto('/classrooms');
		} catch (err: any) {
			error = err.message;
		} finally {
			loading = false;
		}
	}
</script>

<svelte:head>
	<title>Login — Classroom</title>
</svelte:head>

<div class="page">
	<div class="container">
		<div class="auth-wrapper animate-in">
			<div class="card-static auth-card">
				<div class="auth-header">
					<span class="auth-icon">🔑</span>
					<h1>Welcome Back</h1>
					<p class="text-muted">Sign in to your account</p>
				</div>

				{#if error}
					<div class="alert alert-error">{error}</div>
				{/if}

				<form onsubmit={handleLogin} class="auth-form">
					<div class="input-group">
						<label for="email">Email</label>
						<input
							id="email"
							type="email"
							bind:value={email}
							placeholder="you@example.com"
							required
						/>
					</div>

					<div class="input-group">
						<label for="password">Password</label>
						<input
							id="password"
							type="password"
							bind:value={password}
							placeholder="••••••••"
							required
						/>
					</div>

					<button type="submit" class="btn btn-primary btn-full" disabled={loading}>
						{loading ? 'Signing in...' : 'Sign In'}
					</button>
				</form>

				<p class="auth-footer text-muted text-center text-small mt-2">
					Don't have an account? <a href="/register">Create one</a>
				</p>
			</div>
		</div>
	</div>
</div>

<style>
	.auth-wrapper {
		display: flex;
		justify-content: center;
		align-items: center;
		min-height: calc(100vh - 160px);
	}

	.auth-card {
		width: 100%;
		max-width: 420px;
	}

	.auth-header {
		text-align: center;
		margin-bottom: 28px;
	}

	.auth-icon {
		font-size: 2.5rem;
		display: block;
		margin-bottom: 12px;
	}

	.auth-header h1 {
		font-size: 1.75rem;
		margin-bottom: 4px;
	}

	.auth-form {
		display: flex;
		flex-direction: column;
		gap: 16px;
	}

	.btn-full {
		width: 100%;
		padding: 14px;
		margin-top: 8px;
	}

	.auth-footer a {
		font-weight: 600;
	}
</style>
