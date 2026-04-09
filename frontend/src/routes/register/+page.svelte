<script lang="ts">
	import { authApi } from '$lib/api';
	import { user, token } from '$lib/stores';
	import { goto } from '$app/navigation';

	let name = $state('');
	let email = $state('');
	let password = $state('');
	let role = $state('student');
	let error = $state('');
	let loading = $state(false);

	async function handleRegister(e: Event) {
		e.preventDefault();
		error = '';
		loading = true;

		try {
			const res = await authApi.register({ name, email, password, role });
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
	<title>Register — Classroom</title>
</svelte:head>

<div class="page">
	<div class="container">
		<div class="auth-wrapper animate-in">
			<div class="card-static auth-card">
				<div class="auth-header">
					<span class="auth-icon">🚀</span>
					<h1>Create Account</h1>
					<p class="text-muted">Join the classroom community</p>
				</div>

				{#if error}
					<div class="alert alert-error">{error}</div>
				{/if}

				<form onsubmit={handleRegister} class="auth-form">
					<div class="input-group">
						<label for="name">Full Name</label>
						<input
							id="name"
							type="text"
							bind:value={name}
							placeholder="John Doe"
							required
						/>
					</div>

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
							placeholder="Min. 6 characters"
							minlength="6"
							required
						/>
					</div>

					<div class="input-group">
						<label for="role">I am a...</label>
						<select id="role" bind:value={role}>
							<option value="student">Student</option>
							<option value="teacher">Teacher</option>
						</select>
					</div>

					<button type="submit" class="btn btn-primary btn-full" disabled={loading}>
						{loading ? 'Creating account...' : 'Create Account'}
					</button>
				</form>

				<p class="auth-footer text-muted text-center text-small mt-2">
					Already have an account? <a href="/login">Sign in</a>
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
