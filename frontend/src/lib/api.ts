const API_BASE = '/api';

interface RequestOptions {
	method?: string;
	body?: unknown;
	token?: string | null;
}

async function request<T>(endpoint: string, options: RequestOptions = {}): Promise<T> {
	const { method = 'GET', body, token } = options;

	const headers: Record<string, string> = {
		'Content-Type': 'application/json',
	};

	if (token) {
		headers['Authorization'] = `Bearer ${token}`;
	}

	const res = await fetch(`${API_BASE}${endpoint}`, {
		method,
		headers,
		body: body ? JSON.stringify(body) : undefined,
	});

	const data = await res.json();

	if (!res.ok) {
		throw new Error(data.error || 'Something went wrong');
	}

	return data as T;
}

// Auth
export const authApi = {
	register: (body: { name: string; email: string; password: string; role: string }) =>
		request<{ user: App.User; access_token: string }>('/auth/register', { method: 'POST', body }),

	login: (body: { email: string; password: string }) =>
		request<{ user: App.User; access_token: string }>('/auth/login', { method: 'POST', body }),

	me: (token: string) =>
		request<{ user: App.User }>('/auth/me', { token }),
};

// Classrooms
export const classroomApi = {
	list: (token: string) =>
		request<{ classrooms: App.Classroom[] }>('/classrooms', { token }),

	create: (token: string, body: { name: string; description: string }) =>
		request<{ classroom: App.Classroom }>('/classrooms', { method: 'POST', body, token }),

	get: (token: string, id: number) =>
		request<{ classroom: App.Classroom; students: App.Enrollment[] }>(`/classrooms/${id}`, { token }),

	join: (token: string, code: string) =>
		request<{ classroom: App.Classroom }>('/classrooms/join', { method: 'POST', body: { code }, token }),
};

// Announcements
export const announcementApi = {
	list: (token: string, classroomId: number) =>
		request<{ announcements: App.Announcement[] }>(`/classrooms/${classroomId}/announcements`, { token }),

	create: (token: string, classroomId: number, body: { title: string; content: string }) =>
		request<{ announcement: App.Announcement }>(`/classrooms/${classroomId}/announcements`, { method: 'POST', body, token }),
};

// Assignments
export const assignmentApi = {
	list: (token: string, classroomId: number) =>
		request<{ assignments: App.Assignment[] }>(`/classrooms/${classroomId}/assignments`, { token }),

	create: (token: string, classroomId: number, body: { title: string; description: string; due_date?: string }) =>
		request<{ assignment: App.Assignment }>(`/classrooms/${classroomId}/assignments`, { method: 'POST', body, token }),

	submissions: (token: string, assignmentId: number) =>
		request<{ submissions: App.Submission[] }>(`/assignments/${assignmentId}/submissions`, { token }),

	submit: (token: string, assignmentId: number, content: string) =>
		request<{ submission: App.Submission }>(`/assignments/${assignmentId}/submit`, { method: 'POST', body: { content }, token }),

	grade: (token: string, submissionId: number, grade: number) =>
		request<{ submission: App.Submission }>(`/submissions/${submissionId}/grade`, { method: 'PATCH', body: { grade }, token }),
};
