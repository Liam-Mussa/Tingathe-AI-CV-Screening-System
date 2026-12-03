import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { Chip, Field, PasswordField, Bar, VCard, Dropzone, Brand, Icon, Media, vacancyImageSrc } from '../ui.jsx'
import { APP_STATUS } from '../data.js'
import { initReveals } from '../reveal.js'
import { useStore } from '../store.js'

export function Landing() {
  const [{ vacancies }] = useStore()
  const open = vacancies.filter(v => v.status === 'Open')
  const [query, setQuery] = useState('')
  const [category, setCategory] = useState('All categories')
  const categories = [...new Set(open.map(vacancy => vacancy.cat).filter(Boolean))]
  const visibleVacancies = open.filter(vacancy => {
    const matchesCategory = category === 'All categories' || vacancy.cat === category
    const haystack = [vacancy.title, vacancy.cat, vacancy.summary, vacancy.description]
      .concat((vacancy.criteria || []).flatMap(criterion => [criterion[0], criterion[2]?.required_value]))
      .join(' ')
      .toLocaleLowerCase()
    return matchesCategory && haystack.includes(query.trim().toLocaleLowerCase())
  })
  useEffect(() => initReveals(document), [])

  return <>
    <section className="hero hero-cover tp-web-stage">
      <span className="tp-fx" aria-hidden="true" />
      <figure className="hero-photo" style={{ margin: 0 }}>
        <Media src="/images/IMG-20261116-WA0675.jpg.jpeg" alt="Tingathe Private Secondary School students together on campus" />
        <figcaption><Icon n="pin" /> Tingathe Private Secondary School campus</figcaption>
      </figure>
      <div className="hero-copy">
        <span className="eyebrow">Now hiring · {open.length} open {open.length === 1 ? 'role' : 'roles'}</span>
        <h1>Apply once, and know exactly where you stand.</h1>
        <p className="lede">Every open role at Tingathe Private Secondary School in one place. Upload your CV and certificates once, follow each step, and get a decision recorded by a person.</p>
        <div className="hero-cta">
          <a href="#vacancies" className="btn gold">See open vacancies</a>
          <Link to="/register" className="btn ghost">Create account</Link>
        </div>
      </div>
    </section>

    <div className="strip">
      <div>{open.length} open {open.length === 1 ? 'vacancy' : 'vacancies'}</div>
      <div>PDF, Word and scanned files <span>accepted</span></div>
      <div>Track your application <span>online</span></div>
      <div>Final decision by <span>a person</span></div>
    </div>

    <section className="sec" id="vacancies">
      <div className="sec-head" data-reveal="theme" data-reveal-index="0">
        <div><h2>Open vacancies</h2><p>Choose a role to read the requirements and apply. Each vacancy screens against its own requirements.</p></div>
      </div>
      {open.length === 0
        ? <div className="card" data-reveal="theme" data-reveal-index="1"><h3>Nothing open right now</h3><p className="mut p0">There are no vacancies accepting applications today. Create an account and your details will be ready for the next role.</p></div>
        : <>
          <div className="filter-row">
            <Field label="Search vacancies" id="public-vacancy-search" type="search" placeholder="Title, subject or requirement" value={query} onChange={event => setQuery(event.target.value)} />
            <Field label="Category" id="public-vacancy-category" as="select" value={category} onChange={event => setCategory(event.target.value)}>
              <option>All categories</option>{categories.map(item => <option key={item}>{item}</option>)}
            </Field>
          </div>
          {visibleVacancies.length
            ? <div className="vgrid" data-reveal="theme" data-reveal-index="1">{visibleVacancies.map(v => <VCard key={v.id} v={v} to={`/vacancies/${v.id}`} />)}</div>
            : <div className="card"><p className="mut p0">No open vacancies match these filters.</p></div>}
        </>}
    </section>

    <section className="sec alt" id="how-it-works">
      <div className="shell">
        <div className="sec-head" data-reveal="theme" data-reveal-index="0">
          <div><h2>How applying works</h2><p>Three steps, and you can follow progress at any time.</p></div>
        </div>
        <div className="g3" data-reveal="theme" data-reveal-index="1">
          {[['Create your account', 'Register once with your email and phone number. It takes about a minute.'],
            ['Upload your documents', 'Add your CV and certificates. Scans and photos are fine, and you can add more later.'],
            ['Follow your progress', 'See when your application is received, when it is reviewed, and when the Director records a decision.']]
            .map(([t, d], i) => <div className="step" key={t}><b className="n">{i + 1}</b><div><h3>{t}</h3><p>{d}</p></div></div>)}
        </div>
      </div>
    </section>

    <section className="sec" id="about-us">
      <div className="promise" data-reveal="theme" data-reveal-index="0">
        <img className="about-logo" src="/images/tingathe-logo.png" alt="" />
        <div>
          <h2>About Tingathe Private Secondary School</h2>
          <p className="school-motto">Education for a Brighter Future</p>
          <p>Tingathe Private Secondary School offers Form 1 to Form 4, preparing learners for Malawi National Examinations Board (MANEB) examinations.</p>
          <div className="school-facts">
            <div><b>93%</b><span>Reported pass rate in the 2026 Junior Certificate Examinations (JCE).</span></div>
            <div><b>Accessible</b><span>Wheelchair-accessible entrance and parking lot.</span></div>
          </div>
          <p>This careers portal lists open roles and tracks applications. Software supports screening; the Director makes every final recruitment decision.</p>
        </div>
      </div>
    </section>

    <section className="sec alt" id="contact-us">
      <div className="shell">
        <div className="sec-head"><div><h2>Contact us</h2><p>Contact the school or get support with a vacancy or application.</p></div></div>
        <div className="contact-grid">
          <div className="contact-card">
            <div className="contact-school">
              <img src="/images/tingathe-logo.png" alt="" />
              <div><h3>Tingathe Private Secondary School</h3><p className="school-motto">Education for a Brighter Future</p></div>
            </div>
            <div className="contact-details">
              <div className="contact-detail"><span>Phone / WhatsApp</span><a href="tel:+265987557177">+265 987 55 71 77</a><a href="https://wa.me/265987557177" target="_blank" rel="noreferrer">Message on WhatsApp</a></div>
              <div className="contact-detail"><span>Location and mailing address</span><p>Nkhunga / Dwangwa area, Nkhotakota District. P.O. Box 3, Dwangwa, Nkhotakota.</p><p>Listed near the road to Cane Hauliers off the M5, Kanyenda area.</p></div>
              <div className="contact-detail"><span>Accessibility</span><p>Wheelchair-accessible entrance and parking lot.</p></div>
            </div>
            <div className="contact-help">
              <div><h3>Application and vacancy support</h3><p>Sign in to follow an application, or review the published vacancy requirements before applying.</p></div>
              <div className="row" style={{ flexWrap: 'wrap' }}>
                <Link to="/me" className="btn o">My applications</Link>
                <a href="/#vacancies" className="btn">Open vacancies</a>
              </div>
            </div>
          </div>
          <aside className="card contact-hours">
            <h3>Listed school hours</h3>
            <p className="mut">Directory listings differ. Please call ahead to confirm current hours.</p>
            <dl className="hours-list">
              <div><dt>Monday</dt><dd>7:00 AM–1:30 PM <small>Some listings: until 4:30 PM</small></dd></div>
              <div><dt>Tuesday</dt><dd>7:00 AM–3:30 PM <small>Some listings: until 4:30 PM</small></dd></div>
              <div><dt>Wednesday</dt><dd>7:00 AM–3:00 PM <small>Some listings: until 4:30 PM</small></dd></div>
              <div><dt>Thursday</dt><dd>7:00 AM–3:30 PM <small>Some listings: until 4:30 PM</small></dd></div>
              <div><dt>Friday</dt><dd>12:00 AM–5:00 PM <small>Other listings: 7:00 AM–4:30 PM</small></dd></div>
            </dl>
          </aside>
        </div>
      </div>
    </section>

    <section className="closing">
      <div className="closing-inner" data-reveal="theme" data-reveal-index="0">
        <div>
          <h2>Apply once, and know exactly where you stand.</h2>
          <p>Open a vacancy, upload your documents, and follow every step from received to decided.</p>
        </div>
        <div className="row" style={{ gap: 10, flexWrap: 'wrap', justifyContent: 'flex-end' }}>
          <a href="#vacancies" className="btn">See open vacancies</a>
          <Link to="/register" className="btn gold">Create account</Link>
        </div>
      </div>
    </section>
  </>
}

export function MyApplications() {
  const [{ user, applications, vacancies }, { loadApplications }] = useStore()
  const [vacancyFilter, setVacancyFilter] = useState('all')
  const [statusFilter, setStatusFilter] = useState('all')
  const mine = user ? applications : []
  const filtered = mine.filter(application =>
    (vacancyFilter === 'all' || String(application.vacancyId) === vacancyFilter) &&
    (statusFilter === 'all' || String(application.status) === statusFilter)
  )

  return <section className="sec">
    <div className="sec-head"><div><h1>My applications</h1><p>Follow where each application is. Scores are never shown to applicants.</p></div>
      {user && <button className="btn o sm" type="button" onClick={loadApplications}>Refresh</button>}</div>
    {!user && <div className="card col" style={{ maxWidth: 520 }}><h3>You are not signed in</h3><p className="mut p0">Sign in to see the status of your applications, or create an account to apply.</p>
      <div className="row"><Link to="/login" className="btn">Sign in</Link><Link to="/register" className="btn o">Create account</Link></div></div>}
    {user && <>
      <p className="mut">Signed in as <b>{user.name}</b></p>
      <div className="filter-row">
        <Field label="Vacancy" id="my-app-vacancy" as="select" value={vacancyFilter} onChange={event => setVacancyFilter(event.target.value)}>
          <option value="all">All vacancies</option>
          {vacancies.filter(vacancy => mine.some(application => String(application.vacancyId) === String(vacancy.id))).map(vacancy => <option key={vacancy.id} value={vacancy.id}>{vacancy.title}</option>)}
        </Field>
        <Field label="Application status" id="my-app-status" as="select" value={statusFilter} onChange={event => setStatusFilter(event.target.value)}>
          <option value="all">All statuses</option>
          {APP_STATUS.map((status, index) => <option key={status} value={index}>{status}</option>)}
        </Field>
      </div>
      <div className="col">
        {filtered.map(application => {
          const vacancy = vacancies.find(item => String(item.id) === String(application.vacancyId))
          return <article className="card col" key={application.id}>
            <div className="row">
              {vacancy && <Media src={vacancyImageSrc(vacancy.img)} alt="" ratio="96 / 64" />}
              <div style={{ flex: 1 }}><h3>{vacancy?.title || 'Vacancy'}</h3><span className="mut">Applied {application.createdAt} · {application.files.length} document{application.files.length === 1 ? '' : 's'}</span></div>
              <Chip k="b">{APP_STATUS[application.status] || application.statusLabel}</Chip>
            </div>
            <div className="row" style={{ gap: 6 }}>{APP_STATUS.map((status, index) => <Bar key={status} p={index <= application.status ? 100 : 0} />)}</div>
            <div className="row sp mut">{APP_STATUS.map(status => <span key={status}>{status}</span>)}</div>
            {application.decision === 'Shortlisted' && <Chip>Shortlisted for interview</Chip>}
          </article>
        })}
        {filtered.length === 0 && <div className="card"><p className="mut p0">{mine.length ? 'No applications match these filters.' : 'No applications yet. Browse the open vacancies to apply.'}</p></div>}
      </div>
    </>}
  </section>
}

const Side = ({ title, description }) => <div className="authl"><Brand light /><div><h1>{title}</h1><p>{description}</p></div><Media src="/images/IMG-20261116-WA7812.jpg.jpeg" alt="Students and staff outside Tingathe Private Secondary School" /></div>
const AuthTabs = ({ active }) => <div className="tabs"><Link to="/login" className={active === 'login' ? 'on' : ''}>Sign in</Link><Link to="/register" className={active === 'register' ? 'on' : ''}>Create account</Link></div>

export function Login() {
  const go = useNavigate()
  const [{ loading }, { signIn }] = useStore()
  const [form, setForm] = useState({ email: '', password: '' })
  const [error, setError] = useState('')
  const update = key => event => setForm(previous => ({ ...previous, [key]: event.target.value }))
  const submit = event => {
    event.preventDefault()
    setError('')
    if (!/^\S+@\S+\.\S+$/.test(form.email)) return setError('Enter a valid email address.')
    if (!form.password) return setError('Enter your password.')
    signIn(form).then(account => go(account.role === 'director' ? '/admin' : '/me')).catch(requestError => setError(requestError.message))
  }
  return <div className="auth"><Side title="Welcome back." description="Sign in to apply for vacancies or review applications." />
    <div className="authr"><form className="card col" onSubmit={submit}><AuthTabs active="login" /><h1>Sign in</h1>
      <Field label="Email" id="login-email" type="email" required value={form.email} onChange={update('email')} />
      <PasswordField label="Password" id="login-password" required value={form.password} onChange={update('password')} />
      <div className="row sp"><span /><Link to="/forgot-password">Forgot password?</Link></div>
      <button className="btn" type="submit" disabled={loading}>Sign in</button>
      {error && <p className="err" role="alert">{error}</p>}
    </form></div>
  </div>
}

export function Register() {
  const go = useNavigate()
  const [{ loading }, { register }] = useStore()
  const [form, setForm] = useState({ name: '', email: '', phone: '', district: '', password: '', passwordConfirmation: '' })
  const [consent, setConsent] = useState(false)
  const [error, setError] = useState('')
  const update = key => event => setForm(previous => ({ ...previous, [key]: event.target.value }))
  const submit = event => {
    event.preventDefault()
    setError('')
    if (!form.name.trim() || !/^\S+@\S+\.\S+$/.test(form.email)) return setError('Enter your name and a valid email address.')
    if (form.password.length < 8 || !/[A-Z]/.test(form.password) || !/[0-9]/.test(form.password)) return setError('Password must have at least 8 characters, one uppercase letter and one number.')
    if (form.password !== form.passwordConfirmation) return setError('Password confirmation does not match.')
    if (!consent) return setError('You must agree to recruitment document processing.')
    register(form).then(() => go('/me')).catch(requestError => setError(requestError.message))
  }
  return <div className="auth"><Side title="Start your application." description="Create an account once, then apply to any open vacancy." />
    <div className="authr"><form className="card col" onSubmit={submit}><AuthTabs active="register" />
      <Field label="Full name" id="register-name" required value={form.name} onChange={update('name')} />
      <Field label="Email" id="register-email" type="email" required value={form.email} onChange={update('email')} />
      <Field label="Phone" id="register-phone" type="tel" value={form.phone} onChange={update('phone')} />
      <Field label="District" id="register-district" value={form.district} onChange={update('district')} />
      <PasswordField label="Password" id="register-password" required value={form.password} onChange={update('password')} />
      <PasswordField label="Confirm password" id="register-confirm" required value={form.passwordConfirmation} onChange={update('passwordConfirmation')} />
      <label className="consent"><input type="checkbox" checked={consent} onChange={event => setConsent(event.target.checked)} /> I agree to my documents being processed for recruitment screening.</label>
      <button className="btn" type="submit" disabled={loading}>Create account</button>
      {error && <p className="err" role="alert">{error}</p>}
    </form></div>
  </div>
}

export function ForgotPassword() {
  const [{ loading }, { forgotPassword }] = useStore()
  const [email, setEmail] = useState('')
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [token, setToken] = useState('')
  const submit = event => {
    event.preventDefault()
    setError('')
    setMessage('')
    forgotPassword(email).then(result => { setToken(result.reset_token || ''); setMessage(result.message) }).catch(requestError => setError(requestError.message))
  }
  return <div className="auth"><Side title="Recover your account." description="Request a secure password reset link." />
    <div className="authr"><form className="card col" onSubmit={submit}><AuthTabs active="login" /><h1>Forgot password</h1>
      <Field label="Registered email" id="reset-email" type="email" required value={email} onChange={event => setEmail(event.target.value)} />
      <button className="btn" disabled={loading}>Request reset</button>
      {token && <><p className="mut p0">Development reset token:</p><code style={{ overflowWrap: 'anywhere' }}>{token}</code><Link className="btn o" to={`/reset-password/${token}`}>Continue to reset</Link></>}
      {message && <p className="ok">{message}</p>}{error && <p className="err" role="alert">{error}</p>}
    </form></div>
  </div>
}

export function ResetPassword() {
  const { token } = useParams()
  const go = useNavigate()
  const [{ loading }, { resetPassword }] = useStore()
  const [password, setPassword] = useState('')
  const [confirmation, setConfirmation] = useState('')
  const [error, setError] = useState('')
  const submit = event => {
    event.preventDefault()
    setError('')
    if (password !== confirmation) return setError('Password confirmation does not match.')
    resetPassword(token, password, confirmation).then(() => go('/login')).catch(requestError => setError(requestError.message))
  }
  return <div className="auth"><Side title="Choose a new password." description="Use a strong password you have not used before." />
    <div className="authr"><form className="card col" onSubmit={submit}><h1>Reset password</h1>
      <PasswordField label="New password" id="new-password" required value={password} onChange={event => setPassword(event.target.value)} />
      <PasswordField label="Confirm password" id="confirm-password" required value={confirmation} onChange={event => setConfirmation(event.target.value)} />
      <button className="btn" disabled={loading}>Set new password</button>
      {error && <p className="err" role="alert">{error}</p>}
    </form></div>
  </div>
}

export function VacancyDetail() {
  const { id } = useParams(); const go = useNavigate()
  const [{ user, vacancies }, { apply }] = useStore()
  const v = vacancies.find(x => String(x.id) === id) || vacancies[0]
  const [step, setStep] = useState(0); const steps = ['Documents', 'Details', 'Review']
  const [files, setFiles] = useState([])
  const [applicant, setApplicant] = useState({
    full_name: user?.name || user?.full_name || '',
    phone: user?.phone || '',
    district: user?.district || '',
    employment_status: '',
  })
  const [consent, setConsent] = useState(false); const [err, setErr] = useState('')
  useEffect(() => {
    if (!user) return
    setApplicant(previous => ({
      ...previous,
      full_name: previous.full_name || user.name || user.full_name || '',
      phone: previous.phone || user.phone || '',
      district: previous.district || user.district || '',
    }))
  }, [user])
  const updateApplicant = key => event => {
    setApplicant(previous => ({ ...previous, [key]: event.target.value }))
    setErr('')
  }
  if (!v) return <section className="sec"><div className="card"><p className="mut p0">Loading vacancy…</p></div></section>
  const closed = v.status === 'Closed'

  const next = () => {
    if (step === 0 && files.length === 0) return setErr('Please upload your CV to continue.')
    if (step === 1 && !applicant.full_name.trim()) return setErr('Please enter your full name.')
    if (step === 1 && applicant.phone.trim().length < 6) return setErr('Please enter a phone number we can reach you on.')
    if (step === 1 && !applicant.district.trim()) return setErr('Please enter your district.')
    if (step === 1 && !applicant.employment_status) return setErr('Please select your employment status.')
    setErr(''); setStep(step + 1)
  }
  const submit = () => {
    if (!consent) return setErr('Please agree to your documents being processed before applying.')
    if (!user) { go('/login'); return }
    apply({ vacancyId: v.id, applicant, files }).then(() => go('/me')).catch(error => setErr(error.message))
  }
  const onFiles = list => {
    setFiles(previous => {
      const combined = [...previous, ...list]
      return combined.filter((file, index, all) => all.findIndex(item => item.name === file.name) === index)
    })
    setErr('')
  }

  return <>
    <section className="banner">
      <div className="banner-inner">
        <Link to="/" className="back"><Icon n="arrow" /> All vacancies</Link>
        <span className="eyebrow">{v.cat} · {v.type}</span>
        <h1>{v.title}</h1>
        <p>Closes {v.closes}{closed ? ' · closed' : ''}</p>
      </div>
    </section>

    <div className="sec two">
      <div className="col" style={{ gap: 18 }}>
        <div className="card"><h3>About the role</h3><p className="mut" style={{ marginTop: 8, whiteSpace: 'pre-line' }}>{v.description || v.summary}</p></div>
        <div className="card"><h3>What we are looking for</h3><ul className="chk">{v.criteria.map(c => <li key={c[0]}>{c[0]}</li>)}</ul></div>
      </div>

      <aside className="card apply">
        <h3>Apply for this role</h3>
        <ol className="stepper">{steps.map((s, i) => <li key={s} className={i === step ? 'on' : i < step ? 'done' : ''}>{i + 1}. {s}</li>)}</ol>
        {closed && <p className="mut p0">This vacancy has closed. You can still sign in to see the vacancies that are open.</p>}

        {!closed && step === 0 && <>
          <Dropzone label="CV (PDF or Word)" hint="Max 5 MB" onFiles={onFiles} />
          <Dropzone label="Certificates and qualifications" hint="Scans and photos accepted" multiple onFiles={onFiles} />
        </>}

        {!closed && step === 1 && <>
          <Field label="Full name" id="applicant-name" required value={applicant.full_name} onChange={updateApplicant('full_name')} />
          <Field label="Email" id="applicant-email" type="email" value={user?.email || ''} disabled />
          <div className="g2" style={{ gap: 12 }}>
            <Field label="Phone number" id="ph" type="tel" required value={applicant.phone} onChange={updateApplicant('phone')} />
            <Field label="District" id="applicant-district" required value={applicant.district} onChange={updateApplicant('district')} />
          </div>
          <Field label="Employment status" id="employment-status" as="select" required value={applicant.employment_status} onChange={updateApplicant('employment_status')}>
            <option value="">Select employment status</option>
            <option value="Employed">Employed</option>
            <option value="Not employed">Not employed</option>
          </Field>
        </>}

        {!closed && step === 2 && <>
          <p className="mut p0">Applying for <b>{v.title}</b>. Software reads your documents to help the Director compare applications. The Director makes the final decision.</p>
          {files.length > 0 && <div className="row" style={{ flexWrap: 'wrap', gap: 6 }}>{files.map(file => <Chip key={file.name} k="b">{file.name}</Chip>)}</div>}
          <label className="consent"><input type="checkbox" checked={consent} onChange={e => { setConsent(e.target.checked); setErr('') }} /> I agree to my documents being processed for this recruitment.</label>
        </>}

        {err && <p className="err" role="alert">{err}</p>}
        {!closed && <div className="row sp" style={{ marginTop: 4 }}>
          {step > 0 ? <button className="btn g" onClick={() => { setErr(''); setStep(step - 1) }}>Back</button> : <span />}
          {step < 2 ? <button className="btn" onClick={next}>Continue</button> : <button className="btn gold" onClick={submit}>{user ? 'Submit application' : 'Sign in to submit'}</button>}
        </div>}
      </aside>
    </div>
  </>
}
