import { apiClient } from '@/api/client'

export interface ProvisionStudentRequest {
  login_id: string
  first_name?: string
  last_name?: string
  email?: string | null
}

export interface ReissueActivationRequest {
  login_id: string
}

export interface StudentActivationCodeResponse {
  user_id: string
  login_id: string
  first_name: string
  last_name: string
  email: string | null
  user_type: 'student'
  is_active: boolean
  activation_code: string
  expires_at: string
}

export async function provisionStudent(
  payload: ProvisionStudentRequest,
): Promise<StudentActivationCodeResponse> {
  const response = await apiClient.post<StudentActivationCodeResponse>(
    '/accounts/students/provision/',
    payload,
  )
  return response.data
}

export async function reissueStudentActivation(
  payload: ReissueActivationRequest,
): Promise<StudentActivationCodeResponse> {
  const response = await apiClient.post<StudentActivationCodeResponse>(
    '/accounts/students/reissue-activation/',
    payload,
  )
  return response.data
}
