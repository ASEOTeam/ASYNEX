import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { useSearchParams } from 'react-router-dom'
import {
  AlertCircle,
  CheckCircle2,
  ClipboardCheck,
  Plus,
  Save,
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
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogTitle,
} from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { applyServerFormErrors } from '@/features/academics/api/formErrorHelper'
import {
  createAssessment,
  getCourseGradebook,
  recordAssessmentGrades,
  recordFinalGrades,
} from '@/features/grading/api/gradingApi'
import { ConfirmationDialog } from '@/features/students/components/ConfirmationDialog'
import { listTeacherCourses } from '@/features/teacher/api/teacherApi'

const assessmentSchema = z.object({
  title: z.string().trim().min(1, 'grading.validation.titleRequired'),
  assessment_type: z.enum([
    'homework',
    'quiz',
    'midterm',
    'final',
    'project',
    'assignment',
  ]),
  max_score: z.string().trim().min(1, 'grading.validation.maxScoreRequired'),
  due_date: z.string().optional(),
})

type AssessmentFormValues = z.infer<typeof assessmentSchema>

export function TeacherGradesPage() {
  const { t } = useTranslation()
  const [searchParams] = useSearchParams()
  const queryClient = useQueryClient()

  const [selectedCourseId, setSelectedCourseId] = useState(
    () => searchParams.get('course') ?? '',
  )
  const [selectedAssessmentId, setSelectedAssessmentId] = useState('')
  const [assessmentDialogOpen, setAssessmentDialogOpen] = useState(false)
  const [formError, setFormError] = useState<string | null>(null)
  const [confirmFinalOpen, setConfirmFinalOpen] = useState(false)

  const [scoreEdits, setScoreEdits] = useState<Record<string, string>>({})
  const [finalScoreEdits, setFinalScoreEdits] = useState<Record<string, string>>(
    {},
  )
  const [finalLetterEdits, setFinalLetterEdits] = useState<
    Record<string, string>
  >({})

  const [successMsg, setSuccessMsg] = useState<string | null>(null)
  const [actionError, setActionError] = useState<string | null>(null)

  const coursesQuery = useQuery({
    queryKey: ['teacher', 'courses'],
    queryFn: listTeacherCourses,
  })

  const gradebookQuery = useQuery({
    queryKey: ['grading', 'gradebook', selectedCourseId],
    queryFn: () => getCourseGradebook(selectedCourseId),
    enabled: Boolean(selectedCourseId),
  })

  const assessmentForm = useForm<AssessmentFormValues>({
    resolver: zodResolver(assessmentSchema),
    defaultValues: {
      title: '',
      assessment_type: 'assignment',
      max_score: '100',
      due_date: '',
    },
  })

  const createAssessmentMutation = useMutation({
    mutationFn: (values: AssessmentFormValues) =>
      createAssessment({
        course_offering: selectedCourseId,
        title: values.title.trim(),
        assessment_type: values.assessment_type,
        max_score: values.max_score.trim(),
        due_date: values.due_date?.trim() || null,
      }),
    onSuccess: (created) => {
      setAssessmentDialogOpen(false)
      setSelectedAssessmentId(created.id)
      assessmentForm.reset()
      setActionError(null)
      setSuccessMsg(t('grading.messages.assessmentCreated'))
      void queryClient.invalidateQueries({
        queryKey: ['grading', 'gradebook', selectedCourseId],
      })
    },
    onError: (err) =>
      applyServerFormErrors(
        err,
        ['title', 'assessment_type', 'max_score', 'due_date'],
        assessmentForm.setError,
        setFormError,
        t('grading.errors.forbidden'),
        t('grading.errors.unexpected'),
      ),
  })

  const saveGradesMutation = useMutation({
    mutationFn: ({
      assessmentId,
      grades,
    }: {
      assessmentId: string
      grades: { enrollment: string; student: string; score: string }[]
    }) => recordAssessmentGrades(assessmentId, { grades }),
    onSuccess: (res) => {
      setActionError(null)
      setSuccessMsg(t('grading.messages.gradesSaved', { count: res.updated_count }))
      void queryClient.invalidateQueries({
        queryKey: ['grading', 'gradebook', selectedCourseId],
      })
    },
    onError: (err) => {
      setActionError(
        err instanceof ApiError ? err.message : t('grading.errors.unexpected'),
      )
    },
  })

  const saveFinalMutation = useMutation({
    mutationFn: (final_grades: {
      enrollment: string
      student: string
      numeric_score: string
      letter_grade: string
      credits_awarded: number
    }[]) => recordFinalGrades(selectedCourseId, { final_grades }),
    onSuccess: (res) => {
      setConfirmFinalOpen(false)
      setActionError(null)
      setSuccessMsg(
        t('grading.messages.finalGradesSaved', { count: res.updated_count }),
      )
      void queryClient.invalidateQueries({
        queryKey: ['grading', 'gradebook', selectedCourseId],
      })
    },
    onError: (err) => {
      setConfirmFinalOpen(false)
      setActionError(
        err instanceof ApiError ? err.message : t('grading.errors.unexpected'),
      )
    },
  })

  const courses = coursesQuery.data ?? []
  const gradebook = gradebookQuery.data
  const assessments = gradebook?.assessments ?? []
  const students = gradebook?.students ?? []
  const activeAssessmentId = selectedAssessmentId || assessments[0]?.id || ''

  const handleSaveAssessmentGrades = () => {
    if (!activeAssessmentId) return
    const grades = students
      .map((stu) => {
        const existing = stu.grades.find(
          (g) => g.assessment_id === activeAssessmentId,
        )
        const val = scoreEdits[stu.student_id] ?? existing?.score ?? ''
        if (val === '') return null
        return {
          enrollment: stu.enrollment_id,
          student: stu.student_id,
          score: val,
        }
      })
      .filter((g): g is NonNullable<typeof g> => g !== null)

    if (grades.length === 0) {
      setActionError(t('grading.errors.noGradesEntered'))
      return
    }
    setActionError(null)
    saveGradesMutation.mutate({ assessmentId: activeAssessmentId, grades })
  }

  const handleSaveFinalGrades = () => {
    if (!gradebook) return
    const final_grades = students
      .map((stu) => {
        const numeric_score =
          finalScoreEdits[stu.student_id] ??
          stu.final_grade?.numeric_score ??
          ''
        const letter_grade =
          finalLetterEdits[stu.student_id] ??
          stu.final_grade?.letter_grade ??
          ''
        if (!numeric_score || !letter_grade) return null
        return {
          enrollment: stu.enrollment_id,
          student: stu.student_id,
          numeric_score,
          letter_grade: letter_grade.trim().toUpperCase(),
          credits_awarded: gradebook.course_offering.subject_credits,
        }
      })
      .filter((g): g is NonNullable<typeof g> => g !== null)

    if (final_grades.length === 0) {
      setConfirmFinalOpen(false)
      setActionError(t('grading.errors.noGradesEntered'))
      return
    }
    saveFinalMutation.mutate(final_grades)
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-foreground">
            {t('grading.title')}
          </h1>
          <p className="text-sm text-muted-foreground">{t('grading.subtitle')}</p>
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

      <Card>
        <CardHeader>
          <CardTitle>{t('grading.selectCourse.title')}</CardTitle>
          <CardDescription>{t('grading.selectCourse.subtitle')}</CardDescription>
        </CardHeader>
        <CardContent className="flex flex-wrap items-center gap-3">
          <select
            aria-label={t('academics.fields.offering')}
            value={selectedCourseId}
            onChange={(e) => {
              setSelectedCourseId(e.target.value)
              setSelectedAssessmentId('')
              setScoreEdits({})
              setFinalScoreEdits({})
              setFinalLetterEdits({})
              setActionError(null)
              setSuccessMsg(null)
            }}
            className="flex h-10 max-w-md flex-1 rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
          >
            <option value="">{t('academics.placeholders.selectOffering')}</option>
            {courses.map((c) => (
              <option key={c.id} value={c.id}>
                {c.code} — {c.subject_name}
              </option>
            ))}
          </select>

          {selectedCourseId && (
            <Button
              type="button"
              size="sm"
              onClick={() => {
                setFormError(null)
                setAssessmentDialogOpen(true)
              }}
            >
              <Plus className="h-4 w-4" />
              {t('grading.actions.createAssessment')}
            </Button>
          )}
        </CardContent>
      </Card>

      {selectedCourseId && (
        <Card>
          <CardHeader className="flex flex-wrap flex-row items-center justify-between gap-3">
            <div>
              <CardTitle>{t('grading.gradebook.title')}</CardTitle>
              <CardDescription>
                {gradebook
                  ? `${gradebook.course_offering.code} · ${gradebook.students_count} ${t('grading.gradebook.studentsLabel')}`
                  : t('grading.messages.loading')}
              </CardDescription>
            </div>
            {assessments.length > 0 && (
              <select
                aria-label={t('grading.fields.assessment')}
                value={activeAssessmentId}
                onChange={(e) => setSelectedAssessmentId(e.target.value)}
                className="h-9 rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-xs"
              >
                {assessments.map((a) => (
                  <option key={a.id} value={a.id}>
                    {a.title} ({a.assessment_type}, max {a.max_score})
                  </option>
                ))}
              </select>
            )}
          </CardHeader>
          <CardContent className="space-y-4">
            {gradebookQuery.isLoading ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('grading.messages.loading')}
              </p>
            ) : gradebookQuery.isError ? (
              <p role="alert" className="text-sm text-destructive">
                {gradebookQuery.error instanceof ApiError
                  ? gradebookQuery.error.message
                  : t('grading.errors.unexpected')}
              </p>
            ) : students.length === 0 ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('grading.messages.emptyStudents')}
              </p>
            ) : (
              <>
                <div className="overflow-x-auto">
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>{t('auth.loginId')}</TableHead>
                        <TableHead>{t('staffTeachers.detail.fullName')}</TableHead>
                        <TableHead>{t('grading.fields.assessmentScore')}</TableHead>
                        <TableHead>{t('grading.fields.finalNumeric')}</TableHead>
                        <TableHead>{t('grading.fields.finalLetter')}</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {students.map((stu) => {
                        const existingScore =
                          stu.grades.find(
                            (g) => g.assessment_id === activeAssessmentId,
                          )?.score ?? ''
                        const scoreVal =
                          scoreEdits[stu.student_id] ?? existingScore
                        const finalNum =
                          finalScoreEdits[stu.student_id] ??
                          stu.final_grade?.numeric_score ??
                          ''
                        const finalLet =
                          finalLetterEdits[stu.student_id] ??
                          stu.final_grade?.letter_grade ??
                          ''

                        return (
                          <TableRow key={stu.enrollment_id}>
                            <TableCell className="font-mono font-medium">
                              {stu.login_id}
                            </TableCell>
                            <TableCell>{stu.full_name}</TableCell>
                            <TableCell>
                              <Input
                                aria-label={`${t('grading.fields.assessmentScore')} ${stu.login_id}`}
                                value={scoreVal}
                                disabled={!activeAssessmentId}
                                onChange={(e) =>
                                  setScoreEdits((prev) => ({
                                    ...prev,
                                    [stu.student_id]: e.target.value,
                                  }))
                                }
                                className="h-8 w-24 text-xs"
                              />
                            </TableCell>
                            <TableCell>
                              <Input
                                aria-label={`${t('grading.fields.finalNumeric')} ${stu.login_id}`}
                                value={finalNum}
                                onChange={(e) =>
                                  setFinalScoreEdits((prev) => ({
                                    ...prev,
                                    [stu.student_id]: e.target.value,
                                  }))
                                }
                                className="h-8 w-24 text-xs"
                              />
                            </TableCell>
                            <TableCell>
                              <Input
                                aria-label={`${t('grading.fields.finalLetter')} ${stu.login_id}`}
                                value={finalLet}
                                placeholder="A"
                                onChange={(e) =>
                                  setFinalLetterEdits((prev) => ({
                                    ...prev,
                                    [stu.student_id]: e.target.value,
                                  }))
                                }
                                className="h-8 w-20 text-xs uppercase"
                              />
                            </TableCell>
                          </TableRow>
                        )
                      })}
                    </TableBody>
                  </Table>
                </div>

                <div className="flex flex-wrap justify-end gap-2 pt-2">
                  {activeAssessmentId && (
                    <Button
                      type="button"
                      variant="outline"
                      disabled={saveGradesMutation.isPending}
                      onClick={handleSaveAssessmentGrades}
                    >
                      <Save className="h-4 w-4" />
                      {t('grading.actions.saveAssessmentGrades')}
                    </Button>
                  )}
                  <Button
                    type="button"
                    disabled={saveFinalMutation.isPending}
                    onClick={() => setConfirmFinalOpen(true)}
                  >
                    <ClipboardCheck className="h-4 w-4" />
                    {t('grading.actions.saveFinalGrades')}
                  </Button>
                </div>
              </>
            )}
          </CardContent>
        </Card>
      )}

      <Dialog
        open={assessmentDialogOpen}
        onOpenChange={(next) => {
          if (!next) setFormError(null)
          setAssessmentDialogOpen(next)
        }}
      >
        <DialogContent>
          <div className="space-y-4">
            <div>
              <DialogTitle>{t('grading.actions.createAssessment')}</DialogTitle>
              <DialogDescription>
                {t('grading.form.subtitle')}
              </DialogDescription>
            </div>
            {formError && (
              <div
                role="alert"
                className="flex items-start gap-2 rounded-md border border-destructive/40 bg-destructive/10 p-3 text-sm text-destructive"
              >
                <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
                <span>{formError}</span>
              </div>
            )}
            <form
              onSubmit={assessmentForm.handleSubmit((v) => {
                setFormError(null)
                createAssessmentMutation.mutate(v)
              })}
              className="space-y-3"
              noValidate
            >
              <div className="space-y-1">
                <Label htmlFor="ass-title">{t('announcements.fields.title')} *</Label>
                <Input id="ass-title" {...assessmentForm.register('title')} />
                {assessmentForm.formState.errors.title && (
                  <p className="text-xs text-destructive">
                    {t(assessmentForm.formState.errors.title.message ?? '')}
                  </p>
                )}
              </div>
              <div className="grid gap-3 sm:grid-cols-2">
                <div className="space-y-1">
                  <Label htmlFor="ass-type">{t('grading.fields.type')}</Label>
                  <select
                    id="ass-type"
                    {...assessmentForm.register('assessment_type')}
                    className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
                  >
                    <option value="assignment">Assignment</option>
                    <option value="homework">Homework</option>
                    <option value="quiz">Quiz</option>
                    <option value="midterm">Midterm</option>
                    <option value="project">Project</option>
                    <option value="final">Final</option>
                  </select>
                </div>
                <div className="space-y-1">
                  <Label htmlFor="ass-max">{t('grading.fields.maxScore')} *</Label>
                  <Input id="ass-max" {...assessmentForm.register('max_score')} />
                </div>
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => setAssessmentDialogOpen(false)}
                >
                  {t('common.cancel')}
                </Button>
                <Button
                  type="submit"
                  disabled={createAssessmentMutation.isPending}
                >
                  {t('staffTeachers.form.saveChanges')}
                </Button>
              </div>
            </form>
          </div>
        </DialogContent>
      </Dialog>

      <ConfirmationDialog
        open={confirmFinalOpen}
        onOpenChange={setConfirmFinalOpen}
        title={t('grading.confirm.finalTitle')}
        description={t('grading.confirm.finalDesc')}
        confirmLabel={t('grading.actions.saveFinalGrades')}
        cancelLabel={t('common.cancel')}
        onConfirm={handleSaveFinalGrades}
        isPending={saveFinalMutation.isPending}
      />
    </div>
  )
}
