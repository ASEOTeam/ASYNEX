export type PersonnelKind = 'staff' | 'teacher'

export interface BackendCapabilityDescriptor {
  id:
    | 'listing'
    | 'create'
    | 'update'
    | 'status'
    | 'departments'
    | 'rbac'
  labelKey: string
  expectedEndpoint: string
  status: 'missing'
}

export function getPersonnelCapabilities(
  kind: PersonnelKind,
): BackendCapabilityDescriptor[] {
  const userTypeParam = kind === 'staff' ? 'staff' : 'teacher'
  return [
    {
      id: 'listing',
      labelKey: 'staffTeachers.capabilities.listing',
      expectedEndpoint: `GET /api/v1/accounts/users/?user_type=${userTypeParam}`,
      status: 'missing',
    },
    {
      id: 'create',
      labelKey: 'staffTeachers.capabilities.create',
      expectedEndpoint: `POST /api/v1/accounts/${kind === 'staff' ? 'staff' : 'teachers'}/`,
      status: 'missing',
    },
    {
      id: 'update',
      labelKey: 'staffTeachers.capabilities.update',
      expectedEndpoint: 'PATCH /api/v1/accounts/users/{id}/',
      status: 'missing',
    },
    {
      id: 'status',
      labelKey: 'staffTeachers.capabilities.status',
      expectedEndpoint: 'PATCH /api/v1/accounts/users/{id}/ (is_active)',
      status: 'missing',
    },
    {
      id: 'departments',
      labelKey: 'staffTeachers.capabilities.departments',
      expectedEndpoint: 'GET /api/v1/organization/departments/',
      status: 'missing',
    },
    {
      id: 'rbac',
      labelKey: 'staffTeachers.capabilities.rbac',
      expectedEndpoint: 'GET /api/v1/access-control/roles/',
      status: 'missing',
    },
  ]
}
