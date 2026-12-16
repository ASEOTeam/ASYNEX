import { apiClient } from '@/api/client'

export interface AssessmentItem {
  id: string
  course_offering: string
  course_offering_code: string
  subject_code: string
  subject_name: string
  academic_term_id: string
  academic_term_name: string
  title: string
  assessment_type: string
  max_score: string
  due_date: string | null
  is_active: boolean
  created_by: string | null
  created_at: string
  updated_at: string
}

export interface StudentAssessmentGradeItem {
  id: string
  assessment_id: string
  assessment_title: string
  assessment_type: string
  score: string
  max_score: string
  feedback: string
  graded_by: string | null
  updated_at: string
}

export interface StudentFinalGradeItem {
  id: string
  numeric_score: string | null
  letter_grade: string
  credits_awarded: number | null
  note: string
  awarded_by: string | null
  updated_at: string
}

export interface CourseStudentGradebookItem {
  enrollment_id: string
  student_id: string
  login_id: string
  full_name: string
  enrollment_status: string
  is_active: boolean
  grades: StudentAssessmentGradeItem[]
  final_grade: StudentFinalGradeItem | null
}

export interface CourseGradebookResponse {
  course_offering: {
    id: string
    code: string
    subject_code: string
    subject_name: string
    subject_credits: number
    academic_term_id: string
    academic_term_name: string
  }
  assessments_count: number
  assessments: AssessmentItem[]
  students_count: number
  students: CourseStudentGradebookItem[]
}

export async function getCourseGradebook(
  courseId: string,
): Promise<CourseGradebookResponse> {
  const response = await apiClient.get<CourseGradebookResponse>(
    `/grading/courses/${courseId}/grades/`,
  )
  return response.data
}

export async function createAssessment(payload: {
  course_offering: string
  title: string
  assessment_type: string
  max_score: string
  due_date?: string | null
}): Promise<AssessmentItem> {
  const response = await apiClient.post<AssessmentItem>(
    '/grading/assessments/',
    payload,
  )
  return response.data
}

export async function recordAssessmentGrades(
  assessmentId: string,
  payload: {
    grades: {
      enrollment: string
      student: string
      score: string
      feedback?: string
    }[]
  },
): Promise<{ updated_count: number }> {
  const response = await apiClient.put<{ updated_count: number }>(
    `/grading/assessments/${assessmentId}/grades/`,
    payload,
  )
  return response.data
}

export async function recordFinalGrades(
  courseId: string,
  payload: {
    final_grades: {
      enrollment: string
      student: string
      numeric_score: string
      letter_grade: string
      credits_awarded: number
      note?: string
    }[]
  },
): Promise<{ updated_count: number }> {
  const response = await apiClient.put<{ updated_count: number }>(
    `/grading/courses/${courseId}/final-grades/`,
    payload,
  )
  return response.data
}
