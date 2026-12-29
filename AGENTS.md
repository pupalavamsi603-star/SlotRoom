# AGENTS.md — SlotRoom

## Project Context

- Project: SlotRoom — Intelligent Academic Scheduling & Dynamic Rescheduling Platform.
- Event: NEXITH '26 — 24-hour hackathon.
- Team: OptiMax.
- Target users: Academic coordinators and department heads.
- Objective: Deliver a genuinely functional, locally running web application.
- Development tool: Codex only.
- Development time and token usage are strictly limited.

## Core Features

1. Academic Timetable Generation.
2. Minimum-disruption Dynamic Rescheduling.

Complete and verify Feature 1 before implementing Feature 2.

Do not introduce unrelated features or expand the approved scope.

## Technology Stack

- Frontend: React, Vite, Tailwind CSS.
- Backend: Python, FastAPI.
- Optimization: Google OR-Tools CP-SAT.
- Database: SQLite.
- Testing: Pytest.
- Version control: Git.

Do not replace the approved technology stack.

## Architecture

React → FastAPI → OR-Tools CP-SAT + SQLite.

Maintain clear separation between frontend, API routes, database operations, scheduling services, shared constraints and independent validation.

Both core features must reuse the same academic data model and mandatory constraint logic.

## Frontend Theme & Colors (Apple Design)

Apply the Apple design guidelines below ONLY to `frontend/` UI components, colors, typography, spacing, and themes.

Use the installed `apple-design` skill for frontend design and implementation.

- Follow Apple-inspired Human Interface Guidelines.
- Use a premium, professional, light-first visual theme.
- Use neutral backgrounds, readable typography and restrained accent colors.
- Maintain consistent spacing, alignment, border radii and visual hierarchy.
- Design clean navigation, forms, tables, timetable grids and status indicators.
- Prioritize accessibility, readability and responsive layouts.
- Use subtle transitions only where they improve usability.
- Avoid excessive glassmorphism, gradients, shadows and decorative animations.
- Avoid generic AI-generated dashboard aesthetics.
- Do not introduce unnecessary dark/light theme toggles.
- Use consistent semantic colors for valid, affected, rescheduled and invalid sessions.

The design skill must not influence backend architecture, database design, optimization logic or API contracts.

Functional correctness takes priority over visual polish.

## Academic Data Requirements

Support:

- Departments.
- Student batches.
- Subjects.
- Required weekly subject sessions.
- Faculty members.
- Faculty-subject mappings.
- Faculty availability.
- Classrooms and laboratories.
- Academic days and time slots.
- Theory and laboratory sessions.

## Mandatory Scheduling Constraints

- No faculty overlaps.
- No student batch overlaps.
- No classroom or laboratory double-booking.
- Respect faculty availability.
- Respect faculty-subject eligibility.
- Assign appropriate room types.
- Satisfy required weekly subject sessions.
- Support consecutive laboratory periods.

Mandatory constraints must never be sacrificed for optimization preferences.

## Feature 1 — Timetable Generation

- Load academic data.
- Validate inputs.
- Generate schedules using the actual CP-SAT solver.
- Reduce unnecessary timetable gaps.
- Balance academic workload.
- Independently validate generated schedules.
- Display timetable, solver status and quality indicators.
- Persist valid schedules in SQLite.
- Handle infeasible inputs correctly.

## Feature 2 — Dynamic Rescheduling

Implement only after Feature 1 is verified and the next implementation task is authorized.

- Accept faculty unavailability.
- Identify affected sessions.
- Reuse existing mandatory constraints.
- Minimize changed sessions.
- Preserve original allocations wherever possible.
- Compare original and proposed timetables.
- Require coordinator approval before replacing the active timetable.
- Preserve the original schedule if no feasible alternative is found.

## Engineering Rules

- Never mock core scheduling functionality.
- Never hardcode successful solver results or validation metrics.
- Use actual frontend-backend integration.
- Distinguish OPTIMAL, FEASIBLE, INFEASIBLE and UNKNOWN solver statuses.
- Configure bounded solver execution.
- Validate schedules independently of the optimization engine.
- Test successful and unsuccessful scheduling scenarios.
- Keep dependencies minimal.
- Do not add authentication, ERP modules, chatbots, paid AI APIs or machine learning training.
- Do not perform destructive operations without approval.

## Development Workflow

- Inspect existing files before modifying them.
- Implement one authorized milestone at a time.
- Execute commands and tests using available tools.
- Fix critical implementation errors independently.
- Avoid unnecessary architectural changes.
- Do not rewrite working modules without a technical reason.
- Create Git checkpoints after verified milestones.
- Maintain a concise PROGRESS.md.
- Do not begin the next major phase without approval.

## Token Efficiency

- Avoid lengthy explanations and repetitive planning.
- Do not print complete source files in responses.
- Inspect only relevant files.
- Avoid repeated full-repository audits.
- Do not generate unnecessary documentation.
- Reuse existing components and services.
- Prioritize implementation, integration and testing.
- Report blockers immediately.
- Keep milestone summaries concise.

## Progress Reporting

Update PROGRESS.md after each verified milestone with:

- Current phase.
- Completed functionality.
- Test results.
- Remaining tasks.
- Blockers.
- Next action.

Never mark functionality complete without verification.

## Definition of Done

A feature is complete only when:

- The application runs locally.
- Frontend and backend are connected.
- Actual CP-SAT optimization executes successfully.
- Mandatory constraints are independently validated.
- Error and failure scenarios are handled.
- Database persistence works.
- Relevant automated tests pass.

## Final Response Format

After each implementation milestone, report only:

1. Completed functionality.
2. Test results.
3. Remaining issues or blockers.
4. Startup commands, if changed.
5. Recommended next action.