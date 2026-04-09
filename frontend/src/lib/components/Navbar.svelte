<script lang="ts">
	import { user, token, logout } from '$lib/stores';
	import { goto } from '$app/navigation';
	import { page } from '$app/state';

	let currentUser: App.User | null = $state(null);
	let menuOpen = $state(false);

	user.subscribe((u) => (currentUser = u));

	function handleLogout() {
		logout();
		goto('/login');
	}
</script>

<nav class="navbar">
	<div class="navbar-inner container">
		<a href="/" class="navbar-brand">
			<span class="brand-icon">📚</span>
			<span class="brand-text">Classroom</span>
		</a>

		{#if currentUser}
			<div class="navbar-links">
				<a href="/classrooms" class="nav-link" class:active={page.url.pathname.startsWith('/classrooms')}>
					My Classes
				</a>
			</div>

			<div class="navbar-user">
				<div class="user-info">
					<span class="user-name">{currentUser.name}</span>
					<span class="badge {currentUser.role === 'teacher' ? 'badge-teacher' : 'badge-student'}">
						{currentUser.role}
					</span>
				</div>
				<button class="btn btn-secondary btn-sm" onclick={handleLogout}>
					Logout
				</button>
			</div>
		{:else}
			<div class="navbar-auth">
				<a href="/login" class="btn btn-secondary btn-sm">Login</a>
				<a href="/register" class="btn btn-primary btn-sm">Register</a>
			</div>
		{/if}
	</div>
</nav>

<style>
	.navbar {
		position: fixed;
		top: 0;
		left: 0;
		right: 0;
		z-index: 100;
		background: rgba(15, 15, 35, 0.85);
		backdrop-filter: blur(20px);
		border-bottom: 1px solid var(--border-subtle);
	}

	.navbar-inner {
		display: flex;
		align-items: center;
		height: 64px;
		gap: 32px;
	}

	.navbar-brand {
		display: flex;
		align-items: center;
		gap: 10px;
		font-weight: 700;
		font-size: 1.2rem;
		color: var(--text-primary) !important;
	}

	.brand-icon {
		font-size: 1.5rem;
	}

	.brand-text {
		background: var(--gradient-primary);
		-webkit-background-clip: text;
		-webkit-text-fill-color: transparent;
		background-clip: text;
	}

	.navbar-links {
		flex: 1;
		display: flex;
		gap: 8px;
	}

	.nav-link {
		padding: 8px 16px;
		border-radius: var(--radius-sm);
		color: var(--text-secondary) !important;
		font-weight: 500;
		font-size: 0.9rem;
		transition: all var(--transition-fast);
	}

	.nav-link:hover,
	.nav-link.active {
		color: var(--text-primary) !important;
		background: var(--bg-glass);
	}

	.navbar-user {
		display: flex;
		align-items: center;
		gap: 16px;
	}

	.user-info {
		display: flex;
		align-items: center;
		gap: 10px;
	}

	.user-name {
		font-weight: 500;
		font-size: 0.9rem;
		color: var(--text-secondary);
	}

	.navbar-auth {
		display: flex;
		gap: 8px;
		margin-left: auto;
	}

	@media (max-width: 768px) {
		.navbar-inner {
			gap: 16px;
		}

		.user-name {
			display: none;
		}
	}
</style>
