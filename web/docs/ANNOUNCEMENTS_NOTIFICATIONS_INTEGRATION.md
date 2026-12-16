# ASYNEX Web Portal — Sprint 5: Announcements & Notifications Integration

**Branch:** `feat/web-announcements-notifications`  
**Backend Staging:** `https://asynex-backend-staging.onrender.com/api/v1`  
**Status:** Integrated & Verified (`typecheck`, `lint`, `vitest` 31/31, `build` passed)

---

## 1. Connected Backend Endpoints

### Announcements
| Operation | Method & Path | Permission |
|---|---|---|
| List Managed Announcements | `GET /api/v1/announcements/` | `CanPublishAnnouncementPermission` |
| Create Draft Announcement | `POST /api/v1/announcements/` | `CanPublishAnnouncementPermission` |
| Get Announcement Detail | `GET /api/v1/announcements/{id}/` | `CanPublishAnnouncementPermission` |
| Edit Draft Announcement | `PATCH /api/v1/announcements/{id}/` | `CanPublishAnnouncementPermission` (draft only) |
| Delete Draft Announcement | `DELETE /api/v1/announcements/{id}/` | `CanPublishAnnouncementPermission` (draft only) |
| Publish Announcement | `POST /api/v1/announcements/{id}/publish/` | `CanPublishAnnouncementPermission` |
| Archive Announcement | `POST /api/v1/announcements/{id}/archive/` | `CanPublishAnnouncementPermission` |
| Personal Announcement Feed | `GET /api/v1/me/announcements/`, `GET /api/v1/me/announcements/{id}/` | `IsAuthenticatedStudent` |

### Notifications
| Operation | Method & Path | Permission |
|---|---|---|
| Notification Inbox | `GET /api/v1/me/notifications/` | `IsAuthenticatedStudent` |
| Unread Count | `GET /api/v1/me/notifications/unread-count/` | `IsAuthenticatedStudent` |
| Mark Notification as Read | `PATCH /api/v1/me/notifications/{id}/read/` | `IsAuthenticatedStudent` |

---

## 2. Known Limitations & Backend Permission Behavior

1. **Web Push / Device Registration:** `apps.notifications.models.Device.Platform` supports only `android` and `ios` (not `web`). Browser device registration is intentionally not implemented.
2. **Student-Only `/me/*` Endpoints:** `/api/v1/me/announcements/` and `/api/v1/me/notifications/*` enforce `IsAuthenticatedStudent` on Django and return `403 Forbidden` for `staff`/`admin`/`teacher` accounts. The UI handles `403` cleanly with an explicit permission notice.
3. **Department-Scoped Publishing:** Only staff/admin users holding `announcements.publish` RBAC permission and an active `DepartmentMembership` in the target department (or superusers) can manage announcements (`403` otherwise).
