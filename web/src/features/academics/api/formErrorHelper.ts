import type { FieldValues, Path, UseFormSetError } from 'react-hook-form'
import { ApiError } from '@/api/client'

export function applyServerFormErrors<T extends FieldValues>(
  err: unknown,
  fields: readonly Path<T>[],
  setError: UseFormSetError<T>,
  setBanner: (msg: string) => void,
  forbiddenMsg: string,
  unexpectedMsg: string,
) {
  if (err instanceof ApiError) {
    if (err.status === 403) {
      setBanner(forbiddenMsg)
      return
    }
    let mapped = false
    for (const key of fields) {
      const msgs = err.fieldErrors[key]
      if (msgs && msgs.length > 0) {
        setError(key, { type: 'server', message: msgs[0] })
        mapped = true
      }
    }
    if (!mapped || err.fieldErrors.non_field_errors || err.fieldErrors.detail) {
      setBanner(err.message)
    }
    return
  }
  setBanner(unexpectedMsg)
}
