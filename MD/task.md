# Implementation Progress Checklist

## Backend
- [x] Add `kategori` field to `Pekerjaan` model in `models.py`
- [x] Add `TaskSubmission` model in `models.py`
- [x] Update serializers (`kategori` + `TaskSubmissionSerializer`)
- [x] Update views (`TaskSubmissionViewSet` + `submissions_page`)
- [x] Update URLs
- [x] Run migrations (`0006_tasksubmission_pekerjaan_kategori`)

## Templates & Frontend
- [x] Create `submissions.html` template
- [x] Update `task_report.html` (category filter, badges, link to submissions)
- [x] Update `projects.html` wizard with kategori dropdown
- [x] Update `project_detail.html` + `project_detail.js` with kategori
- [x] Update `work_detail.html` + `work_detail.js` with kategori

## Manual Testing
- [x] Create project with pekerjaan + kategori via wizard
- [x] Add/edit pekerjaan with kategori on project detail page
- [x] View kategori on work detail page
- [x] Filter laporan tugas by kategori
- [x] Submit and list tasks on `/submissions/`
