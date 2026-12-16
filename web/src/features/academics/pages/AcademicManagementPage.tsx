import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import {
  AlertCircle,
  BookOpen,
  CheckCircle2,
  Pencil,
  Plus,
  Power,
  Search,
  Trash2,
} from 'lucide-react'
import { ApiError } from '@/api/client'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import {
  createTeachingAssignment,
  listAcademicGroups,
  listAcademicTerms,
  listCourseOfferings,
  listSubjects,
  listTeachingAssignments,
  removeTeachingAssignment,
  updateAcademicGroup,
  updateAcademicTerm,
  updateCourseOffering,
  updateSubject,
  type AcademicGroupItem,
  type AcademicTermItem,
  type CourseOfferingItem,
  type SubjectItem,
  type TeachingAssignmentItem,
} from '@/features/academics/api/academicsApi'
import {
  GroupFormDialog,
  OfferingFormDialog,
} from '@/features/academics/components/GroupAndOfferingDialogs'
import {
  SubjectFormDialog,
  TermFormDialog,
} from '@/features/academics/components/TermAndSubjectDialogs'
import { listUsers } from '@/features/staffTeachers/api/staffTeachersApi'
import { ConfirmationDialog } from '@/features/students/components/ConfirmationDialog'

type AcademicsTab = 'terms' | 'groups' | 'subjects' | 'offerings' | 'assignments'

type ToggleTarget =
  | { kind: 'term'; item: AcademicTermItem }
  | { kind: 'group'; item: AcademicGroupItem }
  | { kind: 'subject'; item: SubjectItem }
  | { kind: 'offering'; item: CourseOfferingItem }

export function AcademicManagementPage() {
  const { t } = useTranslation()
  const queryClient = useQueryClient()

  const [activeTab, setActiveTab] = useState<AcademicsTab>('terms')
  const [groupSearch, setGroupSearch] = useState('')
  const [groupTermFilter, setGroupTermFilter] = useState('')
  const [subjectSearch, setSubjectSearch] = useState('')
  const [offeringSearch, setOfferingSearch] = useState('')
  const [offeringTermFilter, setOfferingTermFilter] = useState('')

  const [termDialogOpen, setTermDialogOpen] = useState(false)
  const [editingTerm, setEditingTerm] = useState<AcademicTermItem | null>(null)

  const [groupDialogOpen, setGroupDialogOpen] = useState(false)
  const [editingGroup, setEditingGroup] = useState<AcademicGroupItem | null>(null)

  const [subjectDialogOpen, setSubjectDialogOpen] = useState(false)
  const [editingSubject, setEditingSubject] = useState<SubjectItem | null>(null)

  const [offeringDialogOpen, setOfferingDialogOpen] = useState(false)
  const [editingOffering, setEditingOffering] =
    useState<CourseOfferingItem | null>(null)

  const [assignOfferingId, setAssignOfferingId] = useState('')
  const [assignTeacherId, setAssignTeacherId] = useState('')
  const [pendingRemoveAssign, setPendingRemoveAssign] =
    useState<TeachingAssignmentItem | null>(null)
  const [pendingToggle, setPendingToggle] = useState<ToggleTarget | null>(null)

  const [successMsg, setSuccessMsg] = useState<string | null>(null)
  const [actionError, setActionError] = useState<string | null>(null)

  const termsQuery = useQuery({
    queryKey: ['academics', 'terms'],
    queryFn: () => listAcademicTerms({ page_size: 100 }),
  })

  const groupsQuery = useQuery({
    queryKey: ['academics', 'groups', groupSearch, groupTermFilter],
    queryFn: () =>
      listAcademicGroups({
        search: groupSearch.trim() || undefined,
        academic_term: groupTermFilter || undefined,
        page_size: 100,
      }),
  })

  const subjectsQuery = useQuery({
    queryKey: ['academics', 'subjects', subjectSearch],
    queryFn: () =>
      listSubjects({
        search: subjectSearch.trim() || undefined,
        page_size: 100,
      }),
  })

  const offeringsQuery = useQuery({
    queryKey: ['academics', 'offerings', offeringSearch, offeringTermFilter],
    queryFn: () =>
      listCourseOfferings({
        search: offeringSearch.trim() || undefined,
        academic_term: offeringTermFilter || undefined,
        page_size: 100,
      }),
  })

  const assignmentsQuery = useQuery({
    queryKey: ['academics', 'assignments'],
    queryFn: () => listTeachingAssignments({ page_size: 100 }),
  })

  const teachersQuery = useQuery({
    queryKey: ['academics', 'teachers'],
    queryFn: () =>
      listUsers({ user_type: 'teacher', is_active: 'true', page_size: 100 }),
  })

  const notifySaved = () => {
    setActionError(null)
    setSuccessMsg(t('academics.messages.saved'))
  }

  const toggleMutation = useMutation({
    mutationFn: async (target: ToggleTarget) => {
      const next = !target.item.is_active
      if (target.kind === 'term') return updateAcademicTerm(target.item.id, { is_active: next })
      if (target.kind === 'group') return updateAcademicGroup(target.item.id, { is_active: next })
      if (target.kind === 'subject') return updateSubject(target.item.id, { is_active: next })
      return updateCourseOffering(target.item.id, { is_active: next })
    },
    onSuccess: () => {
      setPendingToggle(null)
      notifySaved()
      void queryClient.invalidateQueries({ queryKey: ['academics'] })
    },
    onError: (err) => {
      setPendingToggle(null)
      setActionError(
        err instanceof ApiError ? err.message : t('academics.errors.unexpected'),
      )
    },
  })

  const assignMutation = useMutation({
    mutationFn: createTeachingAssignment,
    onSuccess: () => {
      setAssignOfferingId('')
      setAssignTeacherId('')
      notifySaved()
      void queryClient.invalidateQueries({ queryKey: ['academics'] })
    },
    onError: (err) => {
      setActionError(
        err instanceof ApiError ? err.message : t('academics.errors.unexpected'),
      )
    },
  })

  const removeAssignMutation = useMutation({
    mutationFn: removeTeachingAssignment,
    onSuccess: () => {
      setPendingRemoveAssign(null)
      notifySaved()
      void queryClient.invalidateQueries({ queryKey: ['academics'] })
    },
    onError: (err) => {
      setPendingRemoveAssign(null)
      setActionError(
        err instanceof ApiError ? err.message : t('academics.errors.unexpected'),
      )
    },
  })

  const terms = termsQuery.data?.results ?? []
  const groups = groupsQuery.data?.results ?? []
  const subjects = subjectsQuery.data?.results ?? []
  const offerings = offeringsQuery.data?.results ?? []
  const assignments = assignmentsQuery.data?.results ?? []
  const teachers = teachersQuery.data?.results ?? []

  const getQueryError = (err: unknown): string => {
    if (err instanceof ApiError) {
      if (err.status === 401) return t('auth.sessionExpired')
      if (err.status === 403) return t('academics.errors.forbidden')
      return err.message
    }
    return t('academics.errors.unexpected')
  }

  const tabs: { id: AcademicsTab; label: string }[] = [
    { id: 'terms', label: t('academics.tabs.terms') },
    { id: 'groups', label: t('academics.tabs.groups') },
    { id: 'subjects', label: t('academics.tabs.subjects') },
    { id: 'offerings', label: t('academics.tabs.offerings') },
    { id: 'assignments', label: t('academics.tabs.assignments') },
  ]

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-foreground">
            {t('academics.title')}
          </h1>
          <p className="text-sm text-muted-foreground">
            {t('academics.subtitle')}
          </p>
        </div>
        <Badge variant="success">{t('dashboard.apiReady')}</Badge>
      </div>

      {successMsg && (
        <div
          role="status"
          className="flex items-center gap-2 rounded-md border border-emerald-500/40 bg-emerald-500/10 p-3 text-sm text-emerald-700 dark:text-emerald-300"
        >
          <CheckCircle2 className="h-4 w-4 shrink-0" />
          <span>{successMsg}</span>
        </div>
      )}

      {actionError && (
        <div
          role="alert"
          className="flex items-start gap-2 rounded-md border border-destructive/40 bg-destructive/10 p-3 text-sm text-destructive"
        >
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
          <span>{actionError}</span>
        </div>
      )}

      <div className="flex flex-wrap gap-2 border-b border-border pb-2">
        {tabs.map((tab) => (
          <Button
            key={tab.id}
            type="button"
            size="sm"
            variant={activeTab === tab.id ? 'default' : 'outline'}
            onClick={() => {
              setActiveTab(tab.id)
              setSuccessMsg(null)
              setActionError(null)
            }}
          >
            {tab.label}
          </Button>
        ))}
      </div>

      {activeTab === 'terms' && (
        <Card>
          <CardHeader className="flex flex-row items-center justify-between gap-2">
            <div>
              <CardTitle>{t('academics.tabs.terms')}</CardTitle>
              <CardDescription>{t('academics.terms.subtitle')}</CardDescription>
            </div>
            <Button
              type="button"
              size="sm"
              onClick={() => {
                setEditingTerm(null)
                setTermDialogOpen(true)
              }}
            >
              <Plus className="h-4 w-4" />
              {t('academics.terms.createTitle')}
            </Button>
          </CardHeader>
          <CardContent>
            {termsQuery.isLoading ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('academics.messages.loading')}
              </p>
            ) : termsQuery.isError ? (
              <p role="alert" className="text-sm text-destructive">
                {getQueryError(termsQuery.error)}
              </p>
            ) : terms.length === 0 ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('academics.messages.empty')}
              </p>
            ) : (
              <div className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>{t('academics.fields.name')}</TableHead>
                      <TableHead>{t('academics.fields.startDate')}</TableHead>
                      <TableHead>{t('academics.fields.endDate')}</TableHead>
                      <TableHead>{t('staffTeachers.table.status')}</TableHead>
                      <TableHead className="text-right">
                        {t('staffTeachers.table.actions')}
                      </TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {terms.map((term) => (
                      <TableRow key={term.id}>
                        <TableCell className="font-medium">{term.name}</TableCell>
                        <TableCell>{term.start_date}</TableCell>
                        <TableCell>{term.end_date}</TableCell>
                        <TableCell>
                          <Badge variant={term.is_active ? 'success' : 'muted'}>
                            {term.is_active
                              ? t('staffTeachers.status.active')
                              : t('staffTeachers.status.inactive')}
                          </Badge>
                        </TableCell>
                        <TableCell className="text-right">
                          <div className="flex justify-end gap-1.5">
                            <Button
                              type="button"
                              size="sm"
                              variant="outline"
                              onClick={() => {
                                setEditingTerm(term)
                                setTermDialogOpen(true)
                              }}
                            >
                              <Pencil className="h-3.5 w-3.5" />
                              {t('staffTeachers.actions.edit')}
                            </Button>
                            <Button
                              type="button"
                              size="sm"
                              variant={term.is_active ? 'outline' : 'default'}
                              onClick={() =>
                                setPendingToggle({ kind: 'term', item: term })
                              }
                            >
                              <Power className="h-3.5 w-3.5" />
                              {term.is_active
                                ? t('staffTeachers.actions.deactivate')
                                : t('staffTeachers.actions.activate')}
                            </Button>
                          </div>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {activeTab === 'groups' && (
        <Card>
          <CardHeader className="flex flex-row items-center justify-between gap-2">
            <div>
              <CardTitle>{t('academics.tabs.groups')}</CardTitle>
              <CardDescription>{t('academics.groups.subtitle')}</CardDescription>
            </div>
            <Button
              type="button"
              size="sm"
              onClick={() => {
                setEditingGroup(null)
                setGroupDialogOpen(true)
              }}
            >
              <Plus className="h-4 w-4" />
              {t('academics.groups.createTitle')}
            </Button>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid gap-3 sm:grid-cols-2">
              <div className="relative">
                <Search className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
                <Input
                  aria-label={t('staffTeachers.filters.search')}
                  placeholder={t('departments.filters.searchPlaceholder')}
                  className="pl-9"
                  value={groupSearch}
                  onChange={(e) => setGroupSearch(e.target.value)}
                />
              </div>
              <select
                aria-label={t('academics.fields.term')}
                value={groupTermFilter}
                onChange={(e) => setGroupTermFilter(e.target.value)}
                className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
              >
                <option value="">{t('academics.filters.allTerms')}</option>
                {terms.map((term) => (
                  <option key={term.id} value={term.id}>
                    {term.name}
                  </option>
                ))}
              </select>
            </div>
            {groupsQuery.isLoading ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('academics.messages.loading')}
              </p>
            ) : groups.length === 0 ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('academics.messages.empty')}
              </p>
            ) : (
              <div className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>{t('academics.fields.code')}</TableHead>
                      <TableHead>{t('academics.fields.name')}</TableHead>
                      <TableHead>{t('academics.fields.term')}</TableHead>
                      <TableHead>{t('staffTeachers.table.status')}</TableHead>
                      <TableHead className="text-right">
                        {t('staffTeachers.table.actions')}
                      </TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {groups.map((grp) => (
                      <TableRow key={grp.id}>
                        <TableCell className="font-mono font-semibold">
                          {grp.code}
                        </TableCell>
                        <TableCell>{grp.name}</TableCell>
                        <TableCell>{grp.academic_term_name}</TableCell>
                        <TableCell>
                          <Badge variant={grp.is_active ? 'success' : 'muted'}>
                            {grp.is_active
                              ? t('staffTeachers.status.active')
                              : t('staffTeachers.status.inactive')}
                          </Badge>
                        </TableCell>
                        <TableCell className="text-right">
                          <div className="flex justify-end gap-1.5">
                            <Button
                              type="button"
                              size="sm"
                              variant="outline"
                              onClick={() => {
                                setEditingGroup(grp)
                                setGroupDialogOpen(true)
                              }}
                            >
                              <Pencil className="h-3.5 w-3.5" />
                              {t('staffTeachers.actions.edit')}
                            </Button>
                            <Button
                              type="button"
                              size="sm"
                              variant={grp.is_active ? 'outline' : 'default'}
                              onClick={() =>
                                setPendingToggle({ kind: 'group', item: grp })
                              }
                            >
                              <Power className="h-3.5 w-3.5" />
                              {grp.is_active
                                ? t('staffTeachers.actions.deactivate')
                                : t('staffTeachers.actions.activate')}
                            </Button>
                          </div>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {activeTab === 'subjects' && (
        <Card>
          <CardHeader className="flex flex-row items-center justify-between gap-2">
            <div>
              <CardTitle>{t('academics.tabs.subjects')}</CardTitle>
              <CardDescription>{t('academics.subjects.subtitle')}</CardDescription>
            </div>
            <Button
              type="button"
              size="sm"
              onClick={() => {
                setEditingSubject(null)
                setSubjectDialogOpen(true)
              }}
            >
              <Plus className="h-4 w-4" />
              {t('academics.subjects.createTitle')}
            </Button>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="relative max-w-sm">
              <Search className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
              <Input
                aria-label={t('staffTeachers.filters.search')}
                placeholder={t('departments.filters.searchPlaceholder')}
                className="pl-9"
                value={subjectSearch}
                onChange={(e) => setSubjectSearch(e.target.value)}
              />
            </div>
            {subjectsQuery.isLoading ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('academics.messages.loading')}
              </p>
            ) : subjects.length === 0 ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('academics.messages.empty')}
              </p>
            ) : (
              <div className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>{t('academics.fields.code')}</TableHead>
                      <TableHead>{t('academics.fields.name')}</TableHead>
                      <TableHead>{t('academics.fields.credits')}</TableHead>
                      <TableHead>{t('staffTeachers.table.status')}</TableHead>
                      <TableHead className="text-right">
                        {t('staffTeachers.table.actions')}
                      </TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {subjects.map((subj) => (
                      <TableRow key={subj.id}>
                        <TableCell className="font-mono font-semibold">
                          {subj.code}
                        </TableCell>
                        <TableCell>{subj.name}</TableCell>
                        <TableCell>{subj.credits}</TableCell>
                        <TableCell>
                          <Badge variant={subj.is_active ? 'success' : 'muted'}>
                            {subj.is_active
                              ? t('staffTeachers.status.active')
                              : t('staffTeachers.status.inactive')}
                          </Badge>
                        </TableCell>
                        <TableCell className="text-right">
                          <div className="flex justify-end gap-1.5">
                            <Button
                              type="button"
                              size="sm"
                              variant="outline"
                              onClick={() => {
                                setEditingSubject(subj)
                                setSubjectDialogOpen(true)
                              }}
                            >
                              <Pencil className="h-3.5 w-3.5" />
                              {t('staffTeachers.actions.edit')}
                            </Button>
                            <Button
                              type="button"
                              size="sm"
                              variant={subj.is_active ? 'outline' : 'default'}
                              onClick={() =>
                                setPendingToggle({ kind: 'subject', item: subj })
                              }
                            >
                              <Power className="h-3.5 w-3.5" />
                              {subj.is_active
                                ? t('staffTeachers.actions.deactivate')
                                : t('staffTeachers.actions.activate')}
                            </Button>
                          </div>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {activeTab === 'offerings' && (
        <Card>
          <CardHeader className="flex flex-row items-center justify-between gap-2">
            <div>
              <CardTitle>{t('academics.tabs.offerings')}</CardTitle>
              <CardDescription>{t('academics.offerings.subtitle')}</CardDescription>
            </div>
            <Button
              type="button"
              size="sm"
              onClick={() => {
                setEditingOffering(null)
                setOfferingDialogOpen(true)
              }}
            >
              <BookOpen className="h-4 w-4" />
              {t('academics.offerings.createTitle')}
            </Button>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid gap-3 sm:grid-cols-2">
              <div className="relative">
                <Search className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
                <Input
                  aria-label={t('staffTeachers.filters.search')}
                  placeholder={t('departments.filters.searchPlaceholder')}
                  className="pl-9"
                  value={offeringSearch}
                  onChange={(e) => setOfferingSearch(e.target.value)}
                />
              </div>
              <select
                aria-label={t('academics.fields.term')}
                value={offeringTermFilter}
                onChange={(e) => setOfferingTermFilter(e.target.value)}
                className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
              >
                <option value="">{t('academics.filters.allTerms')}</option>
                {terms.map((term) => (
                  <option key={term.id} value={term.id}>
                    {term.name}
                  </option>
                ))}
              </select>
            </div>
            {offeringsQuery.isLoading ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('academics.messages.loading')}
              </p>
            ) : offerings.length === 0 ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('academics.messages.empty')}
              </p>
            ) : (
              <div className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>{t('academics.fields.code')}</TableHead>
                      <TableHead>{t('academics.fields.subject')}</TableHead>
                      <TableHead>{t('academics.fields.term')}</TableHead>
                      <TableHead>{t('academics.fields.groups')}</TableHead>
                      <TableHead>{t('staffTeachers.table.status')}</TableHead>
                      <TableHead className="text-right">
                        {t('staffTeachers.table.actions')}
                      </TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {offerings.map((off) => (
                      <TableRow key={off.id}>
                        <TableCell className="font-mono font-semibold">
                          {off.code}
                        </TableCell>
                        <TableCell>
                          {off.subject_code} — {off.subject_name}
                        </TableCell>
                        <TableCell>{off.academic_term_name}</TableCell>
                        <TableCell>
                          <div className="flex flex-wrap gap-1">
                            {off.academic_groups.length > 0 ? (
                              off.academic_groups.map((g) => (
                                <Badge key={g.id} variant="muted">
                                  {g.code}
                                </Badge>
                              ))
                            ) : (
                              <span className="text-xs text-muted-foreground">—</span>
                            )}
                          </div>
                        </TableCell>
                        <TableCell>
                          <Badge variant={off.is_active ? 'success' : 'muted'}>
                            {off.is_active
                              ? t('staffTeachers.status.active')
                              : t('staffTeachers.status.inactive')}
                          </Badge>
                        </TableCell>
                        <TableCell className="text-right">
                          <div className="flex justify-end gap-1.5">
                            <Button
                              type="button"
                              size="sm"
                              variant="outline"
                              onClick={() => {
                                setEditingOffering(off)
                                setOfferingDialogOpen(true)
                              }}
                            >
                              <Pencil className="h-3.5 w-3.5" />
                              {t('staffTeachers.actions.edit')}
                            </Button>
                            <Button
                              type="button"
                              size="sm"
                              variant={off.is_active ? 'outline' : 'default'}
                              onClick={() =>
                                setPendingToggle({ kind: 'offering', item: off })
                              }
                            >
                              <Power className="h-3.5 w-3.5" />
                              {off.is_active
                                ? t('staffTeachers.actions.deactivate')
                                : t('staffTeachers.actions.activate')}
                            </Button>
                          </div>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {activeTab === 'assignments' && (
        <Card>
          <CardHeader>
            <CardTitle>{t('academics.tabs.assignments')}</CardTitle>
            <CardDescription>{t('academics.assignments.subtitle')}</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid gap-3 sm:grid-cols-3">
              <select
                aria-label={t('academics.fields.offering')}
                value={assignOfferingId}
                onChange={(e) => setAssignOfferingId(e.target.value)}
                className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
              >
                <option value="">{t('academics.placeholders.selectOffering')}</option>
                {offerings
                  .filter((o) => o.is_active)
                  .map((o) => (
                    <option key={o.id} value={o.id}>
                      {o.code} ({o.subject_code})
                    </option>
                  ))}
              </select>

              <select
                aria-label={t('academics.fields.teacher')}
                value={assignTeacherId}
                onChange={(e) => setAssignTeacherId(e.target.value)}
                className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
              >
                <option value="">{t('academics.placeholders.selectTeacher')}</option>
                {teachers.map((tch) => (
                  <option key={tch.id} value={tch.id}>
                    {tch.login_id}
                  </option>
                ))}
              </select>

              <Button
                type="button"
                disabled={
                  !assignOfferingId ||
                  !assignTeacherId ||
                  assignMutation.isPending
                }
                onClick={() =>
                  assignMutation.mutate({
                    course_offering: assignOfferingId,
                    teacher: assignTeacherId,
                  })
                }
              >
                <Plus className="h-4 w-4" />
                {t('academics.assignments.assignAction')}
              </Button>
            </div>

            {assignmentsQuery.isLoading ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('academics.messages.loading')}
              </p>
            ) : assignments.length === 0 ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('academics.messages.empty')}
              </p>
            ) : (
              <div className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>{t('academics.fields.offering')}</TableHead>
                      <TableHead>{t('academics.fields.teacher')}</TableHead>
                      <TableHead>{t('staffTeachers.table.status')}</TableHead>
                      <TableHead className="text-right">
                        {t('staffTeachers.table.actions')}
                      </TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {assignments.map((a) => (
                      <TableRow key={a.id}>
                        <TableCell className="font-mono font-semibold">
                          {a.course_offering_code}
                        </TableCell>
                        <TableCell>
                          <span className="font-mono">{a.teacher_login_id}</span> —{' '}
                          {a.teacher_name}
                        </TableCell>
                        <TableCell>
                          <Badge variant={a.is_active ? 'success' : 'muted'}>
                            {a.is_active
                              ? t('staffTeachers.status.active')
                              : t('staffTeachers.status.inactive')}
                          </Badge>
                        </TableCell>
                        <TableCell className="text-right">
                          {a.is_active && (
                            <Button
                              type="button"
                              size="sm"
                              variant="ghost"
                              aria-label={`${t('departments.members.remove')} ${a.course_offering_code} ${a.teacher_login_id}`}
                              onClick={() => setPendingRemoveAssign(a)}
                            >
                              <Trash2 className="h-3.5 w-3.5 text-destructive" />
                            </Button>
                          )}
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      <TermFormDialog
        open={termDialogOpen}
        onOpenChange={setTermDialogOpen}
        editingTerm={editingTerm}
        onSaved={notifySaved}
      />

      <SubjectFormDialog
        open={subjectDialogOpen}
        onOpenChange={setSubjectDialogOpen}
        editingSubject={editingSubject}
        onSaved={notifySaved}
      />

      <GroupFormDialog
        open={groupDialogOpen}
        onOpenChange={setGroupDialogOpen}
        editingGroup={editingGroup}
        terms={terms}
        onSaved={notifySaved}
      />

      <OfferingFormDialog
        open={offeringDialogOpen}
        onOpenChange={setOfferingDialogOpen}
        editingOffering={editingOffering}
        terms={terms}
        subjects={subjects}
        groups={groups}
        onSaved={notifySaved}
      />

      <ConfirmationDialog
        open={pendingToggle !== null}
        onOpenChange={(open) => {
          if (!open && !toggleMutation.isPending) setPendingToggle(null)
        }}
        title={t('academics.confirm.toggleTitle')}
        description={t('academics.confirm.toggleDesc')}
        confirmLabel={
          pendingToggle?.item.is_active
            ? t('staffTeachers.actions.deactivate')
            : t('staffTeachers.actions.activate')
        }
        cancelLabel={t('common.cancel')}
        onConfirm={() => {
          if (pendingToggle) toggleMutation.mutate(pendingToggle)
        }}
        isPending={toggleMutation.isPending}
        variant={pendingToggle?.item.is_active ? 'destructive' : 'default'}
      />

      <ConfirmationDialog
        open={pendingRemoveAssign !== null}
        onOpenChange={(open) => {
          if (!open && !removeAssignMutation.isPending) {
            setPendingRemoveAssign(null)
          }
        }}
        title={t('academics.confirm.removeAssignTitle')}
        description={t('academics.confirm.removeAssignDesc', {
          teacher: pendingRemoveAssign?.teacher_login_id ?? '',
          course: pendingRemoveAssign?.course_offering_code ?? '',
        })}
        confirmLabel={t('departments.members.remove')}
        cancelLabel={t('common.cancel')}
        onConfirm={() => {
          if (pendingRemoveAssign) {
            removeAssignMutation.mutate(pendingRemoveAssign.id)
          }
        }}
        isPending={removeAssignMutation.isPending}
        variant="destructive"
      />
    </div>
  )
}
