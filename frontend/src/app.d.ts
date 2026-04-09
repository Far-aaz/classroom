// See https://svelte.dev/docs/kit/types#app.d.ts
// for information about these interfaces
declare global {
	namespace App {
		interface User {
			id: number;
			name: string;
			email: string;
			role: 'teacher' | 'student';
			created_at: string;
		}

		interface Classroom {
			id: number;
			name: string;
			description: string;
			code: string;
			teacher_id: number;
			teacher?: User;
			student_count: number;
			created_at: string;
		}

		interface Enrollment {
			id: number;
			user_id: number;
			classroom_id: number;
			enrolled_at: string;
			user?: User;
		}

		interface Announcement {
			id: number;
			classroom_id: number;
			author_id: number;
			title: string;
			content: string;
			created_at: string;
			author?: User;
		}

		interface Assignment {
			id: number;
			classroom_id: number;
			title: string;
			description: string;
			due_date: string | null;
			created_at: string;
			submission_count: number;
			my_submission?: Submission | null;
		}

		interface Submission {
			id: number;
			assignment_id: number;
			student_id: number;
			content: string;
			grade: number | null;
			submitted_at: string;
			student?: User;
		}
	}
}

export {};
