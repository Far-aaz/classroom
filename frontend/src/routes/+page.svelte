<script lang="ts">
	import { user } from '$lib/stores';
	import { goto } from '$app/navigation';

	let currentUser: App.User | null = $state(null);
	user.subscribe((u) => (currentUser = u));

	const features = [
		{ icon: '🏫', title: 'Create Classrooms', desc: 'Teachers can create virtual classrooms and share join codes.' },
		{ icon: '📢', title: 'Announcements', desc: 'Post important announcements to keep students informed.' },
		{ icon: '📝', title: 'Assignments', desc: 'Create and manage assignments with due dates.' },
		{ icon: '✅', title: 'Submissions & Grading', desc: 'Students submit work, teachers review and grade.' },
	];
</script>

<svelte:head>
	<title>Classroom — Learn Together</title>
</svelte:head>

<div class="page">
	<div class="container">
		<!-- Hero -->
		<section class="hero animate-in">
			<div class="hero-badge">✨ Modern Learning Platform</div>
			<h1 class="hero-title">
				Learn <span class="gradient-text">Together</span>,<br />
				Grow Together
			</h1>
			<p class="hero-desc">
				A streamlined classroom platform for teachers and students.
				Create classes, post announcements, assign work, and track progress — all in one place.
			</p>
			<div class="hero-actions">
				{#if currentUser}
					<button class="btn btn-primary" onclick={() => goto('/classrooms')}>
						Go to My Classes →
					</button>
				{:else}
					<button class="btn btn-primary" onclick={() => goto('/register')}>
						Get Started Free →
					</button>
					<button class="btn btn-secondary" onclick={() => goto('/login')}>
						Sign In
					</button>
				{/if}
			</div>
		</section>

		<!-- Features Grid -->
		<section class="features mt-3">
			<div class="grid grid-2">
				{#each features as feature, i}
					<div class="card feature-card animate-in" style="animation-delay: {(i + 1) * 100}ms">
						<span class="feature-icon">{feature.icon}</span>
						<h3>{feature.title}</h3>
						<p class="text-muted mt-1">{feature.desc}</p>
					</div>
				{/each}
			</div>
		</section>
	</div>
</div>

<style>
	.hero {
		text-align: center;
		padding: 40px 0 60px;
	}

	.hero-badge {
		display: inline-block;
		padding: 6px 16px;
		background: rgba(108, 99, 255, 0.1);
		border: 1px solid rgba(108, 99, 255, 0.3);
		border-radius: 100px;
		font-size: 0.85rem;
		font-weight: 500;
		color: var(--accent-primary);
		margin-bottom: 24px;
	}

	.hero-title {
		font-size: 3.5rem;
		font-weight: 800;
		line-height: 1.1;
		letter-spacing: -0.03em;
		margin-bottom: 20px;
	}

	.gradient-text {
		background: var(--gradient-primary);
		-webkit-background-clip: text;
		-webkit-text-fill-color: transparent;
		background-clip: text;
	}

	.hero-desc {
		font-size: 1.15rem;
		color: var(--text-secondary);
		max-width: 600px;
		margin: 0 auto 32px;
		line-height: 1.7;
	}

	.hero-actions {
		display: flex;
		gap: 12px;
		justify-content: center;
		flex-wrap: wrap;
	}

	.feature-card {
		cursor: default;
	}

	.feature-icon {
		font-size: 2rem;
		display: block;
		margin-bottom: 12px;
	}

	@media (max-width: 768px) {
		.hero-title {
			font-size: 2.25rem;
		}

		.hero-desc {
			font-size: 1rem;
		}
	}
</style>
