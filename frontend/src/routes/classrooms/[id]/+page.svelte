<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/state';
	import { goto } from '$app/navigation';
	import { user, token } from '$lib/stores';
	import { classroomApi, announcementApi, assignmentApi } from '$lib/api';

	let currentUser: App.User | null = $state(null);
	let currentToken: string | null = $state(null);

	user.subscribe((u) => (currentUser = u));
	token.subscribe((t) => (currentToken = t));

	let classroom: App.Classroom | null = $state(null);
	let students: App.Enrollment[] = $state([]);
	let announcements: App.Announcement[] = $state([]);
	let assignments: App.Assignment[] = $state([]);
	let loading = $state(true);
	let error = $state('');

	let activeTab: 'announcements' | 'assignments' | 'students' = $state('announcements');

	// Teacher modals
	let showAnnouncementModal = $state(false);
	let showAssignmentModal = $state(false);
	let showSubmissionsModal = $state(false);
	let showSubmitModal = $state(false);

	let modalError = $state('');
	let modalLoading = $state(false);

	// Announcement form
	let annTitle = $state('');
	let annContent = $state('');

	// Assignment form
	let asgTitle = $state('');
	let asgDesc = $state('');
	let asgDue = $state('');

	// Submission form
	let submitContent = $state('');
	let submitAssignmentId = $state(0);

	// Submissions view
	let currentSubmissions: App.Submission[] = $state([]);
	let viewingAssignmentTitle = $state('');

	// Grade
	let gradeValue = $state(0);

	$effect(() => {
		if (!currentToken) {
			goto('/login');
		}
	});

	const classroomId = $derived(Number(page.params.id));
	const isTeacher = $derived(classroom?.teacher_id === currentUser?.id);

	onMount(async () => {
		if (!currentToken) return;
		await loadAll();
	});

	async function loadAll() {
		loading = true;
		error = '';
		try {
			const res = await classroomApi.get(currentToken!, classroomId);
			classroom = res.classroom;
			students = res.students;
			await Promise.all([loadAnnouncements(), loadAssignments()]);
		} catch (err: any) {
			error = err.message;
		} finally {
			loading = false;
		}
	}

	async function loadAnnouncements() {
		const res = await announcementApi.list(currentToken!, classroomId);
		announcements = res.announcements;
	}

	async function loadAssignments() {
		const res = await assignmentApi.list(currentToken!, classroomId);
		assignments = res.assignments;
	}

	async function handleCreateAnnouncement(e: Event) {
		e.preventDefault();
		modalError = '';
		modalLoading = true;
		try {
			await announcementApi.create(currentToken!, classroomId, { title: annTitle, content: annContent });
			showAnnouncementModal = false;
			annTitle = '';
			annContent = '';
			await loadAnnouncements();
		} catch (err: any) {
			modalError = err.message;
		} finally {
			modalLoading = false;
		}
	}

	async function handleCreateAssignment(e: Event) {
		e.preventDefault();
		modalError = '';
		modalLoading = true;
		try {
			await assignmentApi.create(currentToken!, classroomId, {
				title: asgTitle,
				description: asgDesc,
				due_date: asgDue || undefined,
			});
			showAssignmentModal = false;
			asgTitle = '';
			asgDesc = '';
			asgDue = '';
			await loadAssignments();
		} catch (err: any) {
			modalError = err.message;
		} finally {
			modalLoading = false;
		}
	}

	async function viewSubmissions(assignment: App.Assignment) {
		viewingAssignmentTitle = assignment.title;
		try {
			const res = await assignmentApi.submissions(currentToken!, assignment.id);
			currentSubmissions = res.submissions;
			showSubmissionsModal = true;
		} catch (err: any) {
			error = err.message;
		}
	}

	async function handleGrade(submissionId: number, grade: number) {
		try {
			await assignmentApi.grade(currentToken!, submissionId, grade);
			// Reload submissions
			const res = await assignmentApi.submissions(currentToken!, currentSubmissions[0]?.assignment_id);
			currentSubmissions = res.submissions;
		} catch (err: any) {
			error = err.message;
		}
	}

	function openSubmitModal(assignmentId: number) {
		submitAssignmentId = assignmentId;
		submitContent = '';
		modalError = '';
		showSubmitModal = true;
	}

	async function handleSubmit(e: Event) {
		e.preventDefault();
		modalError = '';
		modalLoading = true;
		try {
			await assignmentApi.submit(currentToken!, submitAssignmentId, submitContent);
			showSubmitModal = false;
			await loadAssignments();
		} catch (err: any) {
			modalError = err.message;
		} finally {
			modalLoading = false;
		}
	}

	function formatDate(iso: string | null): string {
		if (!iso) return '—';
		return new Date(iso).toLocaleDateString('en-US', {
			year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit'
		});
	}
</script>

<svelte:head>
	<title>{classroom?.name ?? 'Classroom'} — Classroom</title>
</svelte:head>

<div class="page">
	<div class="container">
		{#if loading}
			<div class="empty-state"><p>Loading classroom...</p></div>
		{:else if error}
			<div class="alert alert-error">{error}</div>
		{:else if classroom}
			<!-- Header -->
			<div class="classroom-header animate-in">
				<div class="header-top">
					<a href="/classrooms" class="back-link">← Back to Classes</a>
				</div>
				<h1>{classroom.name}</h1>
				{#if classroom.description}
					<p class="text-muted mt-1">{classroom.description}</p>
				{/if}
				<div class="header-meta flex gap-2 mt-2 flex-wrap">
					{#if classroom.teacher}
						<span class="badge badge-teacher">👨‍🏫 {classroom.teacher.name}</span>
					{/if}
					<span class="badge badge-student">👥 {classroom.student_count} students</span>
					<span class="code-badge">
						Code: <strong>{classroom.code}</strong>
					</span>
				</div>
			</div>

			<!-- Tabs -->
			<div class="tabs mt-3">
				<button class="tab" class:active={activeTab === 'announcements'} onclick={() => (activeTab = 'announcements')}>
					📢 Announcements
				</button>
				<button class="tab" class:active={activeTab === 'assignments'} onclick={() => (activeTab = 'assignments')}>
					📝 Assignments
				</button>
				<button class="tab" class:active={activeTab === 'students'} onclick={() => (activeTab = 'students')}>
					👥 Students
				</button>
			</div>

			<!-- Announcements Tab -->
			{#if activeTab === 'announcements'}
				{#if isTeacher}
					<button class="btn btn-primary mb-3" onclick={() => { modalError = ''; showAnnouncementModal = true; }}>
						+ Post Announcement
					</button>
				{/if}

				{#if announcements.length === 0}
					<div class="empty-state animate-in">
						<div class="icon">📢</div>
						<p>No announcements yet</p>
					</div>
				{:else}
					<div class="feed">
						{#each announcements as ann, i}
							<div class="card-static feed-item animate-in" style="animation-delay: {i * 60}ms">
								<div class="feed-header">
									<h3>{ann.title}</h3>
									<span class="text-small text-muted">{formatDate(ann.created_at)}</span>
								</div>
								<p class="feed-content mt-1">{ann.content}</p>
								{#if ann.author}
									<div class="feed-author mt-2 text-small text-muted">
										— {ann.author.name}
									</div>
								{/if}
							</div>
						{/each}
					</div>
				{/if}
			{/if}

			<!-- Assignments Tab -->
			{#if activeTab === 'assignments'}
				{#if isTeacher}
					<button class="btn btn-primary mb-3" onclick={() => { modalError = ''; showAssignmentModal = true; }}>
						+ Create Assignment
					</button>
				{/if}

				{#if assignments.length === 0}
					<div class="empty-state animate-in">
						<div class="icon">📝</div>
						<p>No assignments yet</p>
					</div>
				{:else}
					<div class="feed">
						{#each assignments as asg, i}
							<div class="card-static feed-item animate-in" style="animation-delay: {i * 60}ms">
								<div class="feed-header">
									<h3>{asg.title}</h3>
									{#if asg.due_date}
										<span class="badge badge-warning">Due: {formatDate(asg.due_date)}</span>
									{/if}
								</div>
								{#if asg.description}
									<p class="feed-content mt-1">{asg.description}</p>
								{/if}
								<div class="feed-footer mt-2 flex justify-between items-center flex-wrap gap-1">
									<span class="text-small text-muted">
										Created {formatDate(asg.created_at)} · {asg.submission_count} submissions
									</span>
									{#if isTeacher}
										<button class="btn btn-secondary btn-sm" onclick={() => viewSubmissions(asg)}>
											View Submissions
										</button>
									{:else}
										{#if asg.my_submission}
											<div class="flex items-center gap-1">
												<span class="badge badge-success">✅ Submitted</span>
												{#if asg.my_submission.grade !== null && asg.my_submission.grade !== undefined}
													<span class="badge badge-teacher">Grade: {asg.my_submission.grade}/100</span>
												{/if}
											</div>
										{:else}
											<button class="btn btn-primary btn-sm" onclick={() => openSubmitModal(asg.id)}>
												Submit
											</button>
										{/if}
									{/if}
								</div>
							</div>
						{/each}
					</div>
				{/if}
			{/if}

			<!-- Students Tab -->
			{#if activeTab === 'students'}
				{#if students.length === 0}
					<div class="empty-state animate-in">
						<div class="icon">👥</div>
						<p>No students enrolled yet</p>
					</div>
				{:else}
					<div class="students-list">
						{#each students as enrollment, i}
							<div class="student-row animate-in" style="animation-delay: {i * 40}ms">
								<div class="student-avatar">
									{enrollment.user?.name?.charAt(0).toUpperCase() ?? '?'}
								</div>
								<div class="student-info">
									<span class="student-name">{enrollment.user?.name ?? 'Unknown'}</span>
									<span class="text-small text-muted">{enrollment.user?.email}</span>
								</div>
								<span class="text-small text-muted">
									Joined {formatDate(enrollment.enrolled_at)}
								</span>
							</div>
						{/each}
					</div>
				{/if}
			{/if}
		{/if}
	</div>
</div>

<!-- Create Announcement Modal -->
{#if showAnnouncementModal}
	<div class="modal-backdrop" onclick={() => (showAnnouncementModal = false)} role="dialog">
		<div class="modal" onclick={(e) => e.stopPropagation()} role="document">
			<h2>Post Announcement</h2>
			{#if modalError}
				<div class="alert alert-error mb-2">{modalError}</div>
			{/if}
			<form onsubmit={handleCreateAnnouncement}>
				<div class="input-group mb-2">
					<label for="ann-title">Title</label>
					<input id="ann-title" type="text" bind:value={annTitle} placeholder="Announcement title" required />
				</div>
				<div class="input-group">
					<label for="ann-content">Content</label>
					<textarea id="ann-content" bind:value={annContent} placeholder="Write your announcement..." rows="4" required></textarea>
				</div>
				<div class="modal-actions">
					<button type="button" class="btn btn-secondary" onclick={() => (showAnnouncementModal = false)}>Cancel</button>
					<button type="submit" class="btn btn-primary" disabled={modalLoading}>
						{modalLoading ? 'Posting...' : 'Post'}
					</button>
				</div>
			</form>
		</div>
	</div>
{/if}

<!-- Create Assignment Modal -->
{#if showAssignmentModal}
	<div class="modal-backdrop" onclick={() => (showAssignmentModal = false)} role="dialog">
		<div class="modal" onclick={(e) => e.stopPropagation()} role="document">
			<h2>Create Assignment</h2>
			{#if modalError}
				<div class="alert alert-error mb-2">{modalError}</div>
			{/if}
			<form onsubmit={handleCreateAssignment}>
				<div class="input-group mb-2">
					<label for="asg-title">Title</label>
					<input id="asg-title" type="text" bind:value={asgTitle} placeholder="Assignment title" required />
				</div>
				<div class="input-group mb-2">
					<label for="asg-desc">Description</label>
					<textarea id="asg-desc" bind:value={asgDesc} placeholder="Instructions for students..." rows="4"></textarea>
				</div>
				<div class="input-group">
					<label for="asg-due">Due Date (optional)</label>
					<input id="asg-due" type="datetime-local" bind:value={asgDue} />
				</div>
				<div class="modal-actions">
					<button type="button" class="btn btn-secondary" onclick={() => (showAssignmentModal = false)}>Cancel</button>
					<button type="submit" class="btn btn-primary" disabled={modalLoading}>
						{modalLoading ? 'Creating...' : 'Create'}
					</button>
				</div>
			</form>
		</div>
	</div>
{/if}

<!-- Submit Assignment Modal -->
{#if showSubmitModal}
	<div class="modal-backdrop" onclick={() => (showSubmitModal = false)} role="dialog">
		<div class="modal" onclick={(e) => e.stopPropagation()} role="document">
			<h2>Submit Assignment</h2>
			{#if modalError}
				<div class="alert alert-error mb-2">{modalError}</div>
			{/if}
			<form onsubmit={handleSubmit}>
				<div class="input-group">
					<label for="sub-content">Your Answer</label>
					<textarea id="sub-content" bind:value={submitContent} placeholder="Write your submission here..." rows="6" required></textarea>
				</div>
				<div class="modal-actions">
					<button type="button" class="btn btn-secondary" onclick={() => (showSubmitModal = false)}>Cancel</button>
					<button type="submit" class="btn btn-primary" disabled={modalLoading}>
						{modalLoading ? 'Submitting...' : 'Submit'}
					</button>
				</div>
			</form>
		</div>
	</div>
{/if}

<!-- View Submissions Modal -->
{#if showSubmissionsModal}
	<div class="modal-backdrop" onclick={() => (showSubmissionsModal = false)} role="dialog">
		<div class="modal submissions-modal" onclick={(e) => e.stopPropagation()} role="document">
			<h2>Submissions — {viewingAssignmentTitle}</h2>
			{#if currentSubmissions.length === 0}
				<p class="text-muted mt-2">No submissions yet.</p>
			{:else}
				<div class="submissions-list mt-2">
					{#each currentSubmissions as sub}
						<div class="submission-item card-static mb-2">
							<div class="flex justify-between items-center mb-1">
								<strong>{sub.student?.name ?? 'Student'}</strong>
								<span class="text-small text-muted">{formatDate(sub.submitted_at)}</span>
							</div>
							<p class="submission-content">{sub.content}</p>
							<div class="grade-row flex items-center gap-1 mt-2">
								{#if sub.grade !== null && sub.grade !== undefined}
									<span class="badge badge-success">Grade: {sub.grade}/100</span>
								{/if}
								<input
									type="number"
									min="0"
									max="100"
									placeholder="Grade (0-100)"
									class="grade-input"
									value={sub.grade ?? ''}
									onchange={(e) => { gradeValue = Number((e.target as HTMLInputElement).value); }}
								/>
								<button class="btn btn-primary btn-sm" onclick={() => handleGrade(sub.id, gradeValue)}>
									{sub.grade !== null ? 'Update' : 'Grade'}
								</button>
							</div>
						</div>
					{/each}
				</div>
			{/if}
			<div class="modal-actions">
				<button class="btn btn-secondary" onclick={() => (showSubmissionsModal = false)}>Close</button>
			</div>
		</div>
	</div>
{/if}

<style>
	.classroom-header {
		margin-bottom: 8px;
	}

	.classroom-header h1 {
		background: var(--gradient-primary);
		-webkit-background-clip: text;
		-webkit-text-fill-color: transparent;
		background-clip: text;
	}

	.back-link {
		font-size: 0.85rem;
		color: var(--text-secondary) !important;
		margin-bottom: 12px;
		display: inline-block;
	}

	.back-link:hover {
		color: var(--accent-primary) !important;
	}

	.code-badge {
		font-size: 0.8rem;
		color: var(--text-secondary);
		background: rgba(255, 255, 255, 0.05);
		padding: 4px 12px;
		border-radius: 100px;
		border: 1px solid var(--border-subtle);
		font-family: monospace;
	}

	.code-badge strong {
		color: var(--accent-primary);
		letter-spacing: 0.05em;
	}

	/* Feed */
	.feed {
		display: flex;
		flex-direction: column;
		gap: 16px;
	}

	.feed-item {
		padding: 20px 24px;
	}

	.feed-header {
		display: flex;
		justify-content: space-between;
		align-items: flex-start;
		gap: 12px;
		flex-wrap: wrap;
	}

	.feed-content {
		color: var(--text-secondary);
		line-height: 1.7;
		white-space: pre-wrap;
	}

	/* Students */
	.students-list {
		display: flex;
		flex-direction: column;
		gap: 8px;
	}

	.student-row {
		display: flex;
		align-items: center;
		gap: 16px;
		padding: 14px 20px;
		background: var(--bg-card);
		border: 1px solid var(--border-subtle);
		border-radius: var(--radius-md);
		backdrop-filter: blur(10px);
	}

	.student-avatar {
		width: 40px;
		height: 40px;
		border-radius: 50%;
		background: var(--gradient-primary);
		display: flex;
		align-items: center;
		justify-content: center;
		font-weight: 700;
		font-size: 1rem;
		color: white;
		flex-shrink: 0;
	}

	.student-info {
		flex: 1;
		display: flex;
		flex-direction: column;
	}

	.student-name {
		font-weight: 600;
		font-size: 0.95rem;
	}

	/* Submissions modal */
	.submissions-modal {
		max-width: 650px;
		max-height: 80vh;
		overflow-y: auto;
	}

	.submission-content {
		color: var(--text-secondary);
		font-size: 0.9rem;
		line-height: 1.6;
		white-space: pre-wrap;
		background: var(--bg-glass);
		padding: 12px;
		border-radius: var(--radius-sm);
	}

	.grade-input {
		width: 120px !important;
		padding: 6px 12px !important;
		font-size: 0.85rem !important;
	}

	.grade-row {
		flex-wrap: wrap;
	}
</style>
