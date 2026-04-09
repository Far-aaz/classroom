<script lang="ts">
	import { onMount } from 'svelte';
	import { classroomApi } from '$lib/api';
	import { user, token } from '$lib/stores';
	import { goto } from '$app/navigation';

	let currentUser: App.User | null = $state(null);
	let currentToken: string | null = $state(null);
	let classrooms: App.Classroom[] = $state([]);
	let loading = $state(true);
	let error = $state('');

	// Modal states
	let showCreateModal = $state(false);
	let showJoinModal = $state(false);
	let modalError = $state('');
	let modalLoading = $state(false);

	// Form
	let newName = $state('');
	let newDesc = $state('');
	let joinCode = $state('');

	user.subscribe((u) => (currentUser = u));
	token.subscribe((t) => (currentToken = t));

	onMount(async () => {
		if (!currentToken) {
			goto('/login');
			return;
		}
		await loadClassrooms();
	});

	async function loadClassrooms() {
		loading = true;
		error = '';
		try {
			const res = await classroomApi.list(currentToken!);
			classrooms = res.classrooms;
		} catch (err: any) {
			error = err.message;
		} finally {
			loading = false;
		}
	}

	async function handleCreate(e: Event) {
		e.preventDefault();
		modalError = '';
		modalLoading = true;
		try {
			await classroomApi.create(currentToken!, { name: newName, description: newDesc });
			showCreateModal = false;
			newName = '';
			newDesc = '';
			await loadClassrooms();
		} catch (err: any) {
			modalError = err.message;
		} finally {
			modalLoading = false;
		}
	}

	async function handleJoin(e: Event) {
		e.preventDefault();
		modalError = '';
		modalLoading = true;
		try {
			await classroomApi.join(currentToken!, joinCode);
			showJoinModal = false;
			joinCode = '';
			await loadClassrooms();
		} catch (err: any) {
			modalError = err.message;
		} finally {
			modalLoading = false;
		}
	}
</script>

<svelte:head>
	<title>My Classrooms — Classroom</title>
</svelte:head>

<div class="page">
	<div class="container">
		<div class="page-header flex justify-between items-center flex-wrap gap-2">
			<div>
				<h1>My Classrooms</h1>
				<p>
					{#if currentUser?.role === 'teacher'}
						Manage your classrooms and students
					{:else}
						Your enrolled classrooms
					{/if}
				</p>
			</div>
			<div class="flex gap-1">
				{#if currentUser?.role === 'teacher'}
					<button class="btn btn-primary" onclick={() => (showCreateModal = true)}>
						+ Create Class
					</button>
				{:else}
					<button class="btn btn-primary" onclick={() => (showJoinModal = true)}>
						🔗 Join Class
					</button>
				{/if}
			</div>
		</div>

		{#if error}
			<div class="alert alert-error mb-3">{error}</div>
		{/if}

		{#if loading}
			<div class="empty-state">
				<p>Loading classrooms...</p>
			</div>
		{:else if classrooms.length === 0}
			<div class="empty-state animate-in">
				<div class="icon">📚</div>
				<h3>No classrooms yet</h3>
				<p class="mt-1 text-muted">
					{#if currentUser?.role === 'teacher'}
						Create your first classroom to get started!
					{:else}
						Join a classroom using a code from your teacher.
					{/if}
				</p>
			</div>
		{:else}
			<div class="grid grid-2">
				{#each classrooms as classroom, i}
					<a href="/classrooms/{classroom.id}" class="classroom-card card animate-in" style="animation-delay: {i * 80}ms">
						<div class="card-top">
							<div class="card-color" style="background: {getGradient(i)}"></div>
							<h3>{classroom.name}</h3>
							{#if classroom.description}
								<p class="text-muted text-small mt-1">{classroom.description}</p>
							{/if}
						</div>
						<div class="card-bottom">
							<div class="card-meta">
								{#if classroom.teacher}
									<span class="meta-item">👨‍🏫 {classroom.teacher.name}</span>
								{/if}
								<span class="meta-item">👥 {classroom.student_count} students</span>
							</div>
							<div class="card-code">
								<span class="code-label">Code:</span>
								<span class="code-value">{classroom.code}</span>
							</div>
						</div>
					</a>
				{/each}
			</div>
		{/if}
	</div>
</div>

<!-- Create Modal -->
{#if showCreateModal}
	<div class="modal-backdrop" onclick={() => (showCreateModal = false)} role="dialog">
		<div class="modal" onclick={(e) => e.stopPropagation()} role="document">
			<h2>Create Classroom</h2>
			{#if modalError}
				<div class="alert alert-error mb-2">{modalError}</div>
			{/if}
			<form onsubmit={handleCreate}>
				<div class="input-group mb-2">
					<label for="class-name">Classroom Name</label>
					<input id="class-name" type="text" bind:value={newName} placeholder="e.g. Mathematics 101" required />
				</div>
				<div class="input-group">
					<label for="class-desc">Description (optional)</label>
					<textarea id="class-desc" bind:value={newDesc} placeholder="Brief description of the class..." rows="3"></textarea>
				</div>
				<div class="modal-actions">
					<button type="button" class="btn btn-secondary" onclick={() => (showCreateModal = false)}>Cancel</button>
					<button type="submit" class="btn btn-primary" disabled={modalLoading}>
						{modalLoading ? 'Creating...' : 'Create'}
					</button>
				</div>
			</form>
		</div>
	</div>
{/if}

<!-- Join Modal -->
{#if showJoinModal}
	<div class="modal-backdrop" onclick={() => (showJoinModal = false)} role="dialog">
		<div class="modal" onclick={(e) => e.stopPropagation()} role="document">
			<h2>Join Classroom</h2>
			{#if modalError}
				<div class="alert alert-error mb-2">{modalError}</div>
			{/if}
			<form onsubmit={handleJoin}>
				<div class="input-group">
					<label for="join-code">Classroom Code</label>
					<input id="join-code" type="text" bind:value={joinCode} placeholder="Enter 6-character code" required />
				</div>
				<div class="modal-actions">
					<button type="button" class="btn btn-secondary" onclick={() => (showJoinModal = false)}>Cancel</button>
					<button type="submit" class="btn btn-primary" disabled={modalLoading}>
						{modalLoading ? 'Joining...' : 'Join'}
					</button>
				</div>
			</form>
		</div>
	</div>
{/if}

<script lang="ts" module>
	const gradients = [
		'linear-gradient(135deg, #6c63ff, #3f51b5)',
		'linear-gradient(135deg, #ff6b9d, #c2185b)',
		'linear-gradient(135deg, #4ecdc4, #00897b)',
		'linear-gradient(135deg, #ffa726, #ef6c00)',
		'linear-gradient(135deg, #ab47bc, #6a1b9a)',
		'linear-gradient(135deg, #29b6f6, #0277bd)',
	];

	function getGradient(index: number): string {
		return gradients[index % gradients.length];
	}
</script>

<style>
	.classroom-card {
		text-decoration: none !important;
		color: inherit !important;
		display: flex;
		flex-direction: column;
		justify-content: space-between;
		overflow: hidden;
		padding: 0;
	}

	.card-top {
		padding: 20px 24px;
		position: relative;
	}

	.card-color {
		position: absolute;
		top: 0;
		left: 0;
		right: 0;
		height: 4px;
	}

	.card-bottom {
		padding: 16px 24px;
		border-top: 1px solid var(--border-subtle);
		display: flex;
		justify-content: space-between;
		align-items: center;
		flex-wrap: wrap;
		gap: 8px;
	}

	.card-meta {
		display: flex;
		gap: 16px;
	}

	.meta-item {
		font-size: 0.8rem;
		color: var(--text-secondary);
	}

	.card-code {
		display: flex;
		gap: 6px;
		align-items: center;
	}

	.code-label {
		font-size: 0.75rem;
		color: var(--text-muted);
	}

	.code-value {
		font-family: monospace;
		font-size: 0.85rem;
		font-weight: 600;
		color: var(--accent-primary);
		background: rgba(108, 99, 255, 0.1);
		padding: 2px 8px;
		border-radius: 4px;
	}
</style>
