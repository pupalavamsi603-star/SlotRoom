import React, { useEffect, useState } from 'react'

function Icon({ name }) {
  const paths = {
    calendar: 'M4 6h16v14H4zM4 10h16M8 4v4m8-4v4m-8 6h2m3 0h2m-7 3h2m3 0h2',
    layers: 'm12 4 8 4-8 4-8-4 8-4Zm-8 8 8 4 8-4M4 16l8 4 8-4',
    people: 'M16 20v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2m16 0v-2a4 4 0 0 0-3-4M14 8a4 4 0 1 1-8 0 4 4 0 0 1 8 0Zm2-4a4 4 0 0 1 0 8',
    book: 'M12 6v14M4 5h4a4 4 0 0 1 4 2 4 4 0 0 1 4-2h4v13h-4a5 5 0 0 0-4 2 5 5 0 0 0-4-2H4z',
    building: 'M4 20h16M6 20V5h12v15M9 9h1m4 0h1m-6 4h1m4 0h1m-4 7v-3h2v3',
    play: 'm9 5 11 7-11 7z',
    check: 'm5 12 4 4L19 6',
  }
  return <svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.65" strokeLinecap="round" strokeLinejoin="round"><path d={paths[name]} /></svg>
}

async function request(path, method = 'GET') {
  let response
  try {
    response = await fetch('/api' + path, { method })
  } catch {
    throw new Error('Could not connect to SlotRoom. Check that the backend is running and try again.')
  }
  const body = await response.json().catch(() => null)
  if (!response.ok || !body) {
    throw new Error(typeof body?.detail === 'string' ? body.detail : 'The server could not complete the request. Check that the backend is running and try again.')
  }
  return body
}

function Resources({ data }) {
  const counts = [
    ['Departments', data.departments.length, 'building'],
    ['Student batches', data.batches.length, 'layers'],
    ['Subjects', data.subjects.length, 'book'],
    ['Faculty members', data.faculty.length, 'people'],
    ['Classrooms & labs', data.rooms.length, 'building'],
  ]
  return (
    <section aria-labelledby="resources-title">
      <div className="section-label"><h2 id="resources-title">Academic resources</h2><span>{data.name}</span></div>
      <dl className="resources">{counts.map(([label, count, icon]) => (
        <div className="resource" key={label}>
          <span className="resource-icon"><Icon name={icon} /></span>
          <div><dt>{label}</dt><dd>{count}</dd></div>
        </div>
      ))}</dl>
    </section>
  )
}

function Timetable({ data, timetable, batchId, pending }) {
  if (!timetable) {
    return <div className="empty"><span className="empty-icon"><Icon name="calendar" /></span>
      <h3>{pending ? 'Generating timetable' : 'Your timetable will appear here'}</h3>
      <p>{pending ? 'Checking faculty coverage, room availability, and weekly requirements.' : 'Select Generate Timetable to schedule the loaded academic dataset.'}</p>
    </div>
  }

  const subjects = Object.fromEntries(data.subjects.map(subject => [subject.id, subject]))
  const faculty = Object.fromEntries(data.faculty.map(person => [person.id, person.name]))
  const rooms = Object.fromEntries(data.rooms.map(room => [room.id, room.name]))
  const sessions = new Map()
  for (const session of timetable.sessions.filter(item => item.batch_id === batchId)) {
    for (const period of session.period_ids) sessions.set(JSON.stringify([session.day_id, period]), session)
  }
  const loads = timetable.validation.daily_periods_by_batch[batchId]
  return (
    <div className="timetable-scroll" tabIndex={0} role="region" aria-label="Weekly timetable, scroll horizontally when needed">
      <table>
        <caption className="sr-only">Weekly timetable for {data.batches.find(batch => batch.id === batchId)?.name}</caption>
        <thead><tr><th scope="col">Time</th>{data.days.map(day => (
          <th key={day.id} scope="col">{day.name}<small>{loads[day.id]} periods</small></th>
        ))}</tr></thead>
        <tbody>{data.periods.map((period, index) => {
          const previous = data.periods[index - 1]
          return <React.Fragment key={period.id}>
            {previous && previous.end < period.start && (
              <tr className="break-row"><th scope="row">{previous.end}–{period.start}</th><td colSpan={data.days.length}>Break</td></tr>
            )}
            <tr>
              <th scope="row">{period.start}<small>{period.end}</small></th>
              {data.days.map(day => {
                const session = sessions.get(JSON.stringify([day.id, period.id]))
                if (!session) return <td key={day.id}><span className="free" aria-label="Free period">—</span></td>
                if (session.period_ids[0] !== period.id) return null
                const subject = subjects[session.subject_id]
                const duration = session.period_ids.length
                return <td key={day.id} rowSpan={duration} className={duration > 1 ? 'multi-period' : undefined}>
                  <div className={'session ' + subject.kind}>
                    <span className="session-type">{subject.id} · {subject.kind === 'lab' ? 'Lab' : 'Theory'}</span>
                    <strong>{subject.name}</strong>
                    {duration > 1 && <span>{period.start}–{data.periods[index + duration - 1].end} · {duration} periods</span>}
                    <span>{faculty[session.faculty_id]}</span>
                    <span>{rooms[session.room_id]}</span>
                  </div>
                </td>
              })}
            </tr>
          </React.Fragment>
        })}</tbody>
      </table>
    </div>
  )
}

function RunDetails({ run, timetable, pending }) {
  const feasible = run?.status === 'FEASIBLE' || run?.status === 'OPTIMAL'
  const report = timetable?.validation
  return (
    <aside className="details" aria-label="Generation details">
      <section className="panel side-panel">
        <h2>Solver run</h2>
        <div className="run-status" aria-live="polite">
          <span className={'status ' + (pending || !run ? '' : feasible ? 'good' : run.status === 'INFEASIBLE' ? 'bad' : 'warning')}>
            {pending ? 'Running' : run?.status ?? 'Ready'}
          </span>
          {run && !pending && <span className="timing">{run.execution_time_seconds.toFixed(3)} s</span>}
        </div>
        {pending && <p>Checking possible allocations.</p>}
        {!pending && <p>{run?.message ?? (
          run?.status === 'OPTIMAL' ? 'Best timetable proven for the optimization objective.' :
          feasible ? 'The solver found a valid timetable.' : 'Generate a timetable to see solver results.'
        )}</p>}
      </section>
      <section className="panel side-panel">
        <h2>Constraint validation</h2>
        {!report && <p>Validation runs independently after the solver finds a timetable.</p>}
        {report && <>
          <p className="validation-ok"><Icon name="check" /> {report.violation_count} mandatory violations</p>
          <dl className="report">
            <div><dt>Weekly sessions scheduled</dt><dd>{report.scheduled_sessions} / {report.required_sessions}</dd></div>
            <div><dt>Batch–subject targets met</dt><dd>{report.weekly_sessions_met} / {report.weekly_requirements}</dd></div>
            <div><dt>Internal gap periods</dt><dd>{report.gap_periods}</dd></div>
          </dl>
        </>}
      </section>
    </aside>
  )
}

export default function App() {
  const [workspace, setWorkspace] = useState(null)
  const [departmentId, setDepartment] = useState('')
  const [batchId, setBatch] = useState('')
  const [run, setRun] = useState(null)
  const [busy, setBusy] = useState('initial')
  const [error, setError] = useState('')

  function applyWorkspace(next) {
    const firstBatch = next.dataset.batches[0]
    setWorkspace(next)
    setDepartment(firstBatch.department_id)
    setBatch(firstBatch.id)
    setRun(next.timetable)
  }

  async function load(sample = false) {
    setBusy(sample ? 'sample' : 'initial')
    setError('')
    try {
      applyWorkspace(await request(sample ? '/dataset/sample' : '/workspace', sample ? 'POST' : 'GET'))
    } catch (failure) {
      setError(failure.message)
    } finally {
      setBusy('')
    }
  }

  useEffect(() => { load() }, [])

  async function generate() {
    setBusy('generate')
    setError('')
    try {
      const result = await request('/timetables/generate', 'POST')
      if (result.dataset_id !== workspace.dataset_id) {
        applyWorkspace(await request('/workspace'))
        setError('The active dataset changed. Generate a timetable for the dataset now shown.')
      } else {
        setRun(result)
        if (result.id) setWorkspace({ ...workspace, timetable: result })
      }
    } catch (failure) {
      setError(failure.message)
    } finally {
      setBusy('')
    }
  }

  const data = workspace?.dataset
  const timetable = workspace?.timetable
  const availableBatches = data?.batches.filter(batch => batch.department_id === departmentId) ?? []
  return (
    <>
      <header className="app-header"><div className="shell header-inner">
        <span className="brand-mark"><Icon name="calendar" /></span><span className="brand">SlotRoom</span>
        <span className="header-label">Academic scheduling</span>
      </div></header>
      <main className="shell">
        <div className="intro flex flex-wrap items-end justify-between gap-5">
          <div><h1>Timetable planning</h1><p>Generate a weekly schedule for your departments and student batches.</p></div>
          <div className="actions flex flex-wrap gap-2">
            <button className="secondary" disabled={!!busy} onClick={() => load(true)}>
              <Icon name="layers" />{busy === 'sample' ? 'Loading Sample…' : 'Load Sample Data'}
            </button>
            <button className="primary" disabled={!!busy || !data} onClick={generate}>
              <Icon name="play" />{busy === 'generate' ? 'Generating…' : 'Generate Timetable'}
            </button>
          </div>
        </div>
        {error && <div className="error" role="alert">{error} {!data && <button className="secondary" onClick={() => load()}>Retry</button>}</div>}
        {!data && !error && <p role="status">Loading academic resources…</p>}
        {data && <>
          <Resources data={data} />
          <div className="workspace-grid">
            <section className="panel calendar-panel" aria-labelledby="weekly-title">
              <div className="calendar-toolbar">
                <div><h2 id="weekly-title">Weekly timetable</h2>
                  <p>{timetable ? 'Saved timetable · #' + timetable.id : 'Select a department and batch to view its schedule.'}</p>
                </div>
                <div className="filters">
                  <label>Department<select value={departmentId} onChange={event => {
                    const id = event.target.value
                    setDepartment(id)
                    setBatch(data.batches.find(batch => batch.department_id === id)?.id ?? '')
                  }}>{data.departments.map(department => (
                    <option key={department.id} value={department.id}>{department.name}</option>
                  ))}</select></label>
                  <label>Batch<select value={batchId} disabled={!availableBatches.length} onChange={event => setBatch(event.target.value)}>
                    {!availableBatches.length && <option value="">No batches</option>}
                    {availableBatches.map(batch => <option key={batch.id} value={batch.id}>{batch.name}</option>)}
                  </select></label>
                </div>
              </div>
              {batchId ? <Timetable data={data} timetable={timetable} batchId={batchId} pending={busy === 'generate'} /> :
                <div className="empty"><p>This department has no student batches.</p></div>}
              {timetable && batchId && <div className="legend"><span><i className="theory" /> Theory</span><span><i className="lab" /> Laboratory</span></div>}
            </section>
            <RunDetails run={run} timetable={timetable} pending={busy === 'generate'} />
          </div>
        </>}
      </main>
    </>
  )
}
