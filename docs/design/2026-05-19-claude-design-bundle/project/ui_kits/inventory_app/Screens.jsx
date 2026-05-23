/**
 * Screen components — one per Django template in the source.
 * Each renders inside the PageShell and is wired by App.jsx.
 */

const { useState } = React;

/* ============================================================
   Login — mirrors app/templates/registration/login.html
   Extended for the prototype: pick which member you're signed in
   as, so the four-eyes return flow can be demonstrated.
   ============================================================ */
window.LoginScreen = function LoginScreen({ members, onLogin, onGoSignup }) {
  const [email, setEmail] = useState("mara@uni-goettingen.de");
  const [password, setPassword] = useState("");
  const [userId, setUserId] = useState(members?.[0]?.id ?? "");
  const [formError, setFormError] = useState("");

  function submit(e) {
    e.preventDefault();
    if (!password) {
      setFormError("Please enter a correct E-Mail and password. Note that both fields may be case-sensitive.");
      return;
    }
    setFormError("");
    const user = members?.find((m) => m.id === userId);
    onLogin(user);
  }

  return (
    <>
      <H1>Anmelden</H1>
      <form className="fi-form fi-form--narrow" onSubmit={submit} noValidate>
        {formError && <FormError>{formError}</FormError>}
        <div className="fi-field-stack">
          <Field label="E-Mail" required id="login-email">
            <Input id="login-email" value={email} onChange={setEmail} type="email" autoFocus />
          </Field>
          <Field label="Passwort" required id="login-pw">
            <Input id="login-pw" type="password" value={password} onChange={setPassword} />
          </Field>
          {members && (
            <Field label="Demo — als Mitglied anmelden" id="login-user">
              <Select id="login-user" value={userId} onChange={setUserId}>
                {members.map((m) => <option key={m.id} value={m.id}>{m.name}</option>)}
              </Select>
            </Field>
          )}
        </div>
        <PrimaryButton type="submit" onClick={submit}>Anmelden</PrimaryButton>
        <p className="fi-help">
          <TextLink onClick={onGoSignup}>Noch kein Konto? Registrieren</TextLink>
        </p>
      </form>
    </>
  );
};

/* ============================================================
   Signup — mirrors registration/signup.html
   ============================================================ */
window.SignupScreen = function SignupScreen({ onSignup, onGoLogin }) {
  const [form, setForm] = useState({ email: "", first_name: "", last_name: "", password1: "", password2: "" });
  const set = (k) => (v) => setForm((s) => ({ ...s, [k]: v }));

  function submit(e) {
    e.preventDefault();
    onSignup();
  }

  return (
    <>
      <H1>Registrieren</H1>
      <form className="fi-form" onSubmit={submit} noValidate>
        <div className="fi-field-stack">
          <Field label="E-Mail" required id="su-email">
            <Input id="su-email" type="email" value={form.email} onChange={set("email")} />
          </Field>
          <Field label="Vorname" required id="su-fn">
            <Input id="su-fn" value={form.first_name} onChange={set("first_name")} />
          </Field>
          <Field label="Nachname" required id="su-ln">
            <Input id="su-ln" value={form.last_name} onChange={set("last_name")} />
          </Field>
          <Field label="Passwort" required id="su-p1">
            <Input id="su-p1" type="password" value={form.password1} onChange={set("password1")} />
          </Field>
          <Field label="Passwort (Wiederholung)" required id="su-p2">
            <Input id="su-p2" type="password" value={form.password2} onChange={set("password2")} />
          </Field>
        </div>
        <PrimaryButton type="submit" onClick={submit}>Konto anlegen</PrimaryButton>
        <p className="fi-help">
          <TextLink onClick={onGoLogin}>Bereits ein Konto? Anmelden</TextLink>
        </p>
      </form>
    </>
  );
};

/* ============================================================
   Signup pending — registration/signup_pending.html
   ============================================================ */
window.SignupPendingScreen = function SignupPendingScreen({ onGoLogin }) {
  return (
    <>
      <H1>Konto wird geprüft</H1>
      <p className="fi-body">
        Vielen Dank für deine Registrierung. Eine Vereinsadministratorin oder ein
        Vereinsadministrator prüft dein Konto und schaltet es frei. Sobald das
        geschehen ist, kannst du dich anmelden.
      </p>
      <p className="fi-help">
        <TextLink onClick={onGoLogin}>Bereits freigeschaltet? Zur Anmeldung</TextLink>
      </p>
    </>
  );
};

/* ============================================================
   Material lookup — items/templates/items/item_lookup.html
   ============================================================ */
window.LookupScreen = function LookupScreen({ db, onFound }) {
  const [code, setCode] = useState("");
  const [emptySubmission, setEmptySubmission] = useState(false);
  const [notFound, setNotFound] = useState(false);

  function submit(e) {
    e.preventDefault();
    const normalized = code.trim().toUpperCase();
    if (!normalized) { setEmptySubmission(true); setNotFound(false); return; }
    setEmptySubmission(false);
    const hit = db.findByCode(normalized);
    if (hit) { setNotFound(false); onFound(hit); }
    else     { setNotFound(true); }
  }

  return (
    <>
      <H1>Material suchen</H1>
      <form className="fi-form fi-form--narrow" onSubmit={submit} noValidate>
        <Field label="Code am Material" id="lookup-code">
          <input
            id="lookup-code"
            className="fi-input fi-input--code"
            value={code}
            onChange={(e) => setCode(e.target.value)}
            autoFocus
            placeholder="W-12"
            autoCapitalize="characters"
            autoCorrect="off"
            spellCheck={false}
          />
        </Field>
        {emptySubmission && <p className="fi-error-inline">Bitte einen Code eingeben.</p>}
        {notFound && <p className="fi-error-inline">Kein Material mit diesem Code gefunden.</p>}
        <PrimaryButton type="submit" hero onClick={submit}>Suchen</PrimaryButton>
      </form>
    </>
  );
};

/* ============================================================
   Material detail — items/templates/items/item_detail.html
   ============================================================ */
window.ItemDetailScreen = function ItemDetailScreen({ item, session, db, onBack, onMarkCondition, onOpenSession }) {
  const aliases = item.aliases;
  const canonical = aliases.find((a) => a.is_canonical);
  const borrower = session ? db.memberById(session.borrower_id) : null;
  const overdue = session && (new Date() - new Date(session.opened_at)) > 14 * 24 * 60 * 60 * 1000;
  return (
    <article className="fi-article">
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 16, flexWrap: "wrap" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          <CategoryIcon category={item.category} size={40} />
          <H1 size="detail">{canonical?.code ?? `Gegenstand #${item.id}`}</H1>
        </div>
        {session && <LoanStatePill state={overdue ? "overdue" : "active"} />}
      </header>

      <section>
        <SectionLabel>Codes</SectionLabel>
        <ul className="fi-alias-row">
          {aliases.map((a) => (
            <AliasPill key={a.code} code={a.code} canonical={a.is_canonical} />
          ))}
        </ul>
      </section>

      <dl className="fi-dl">
        <div className="fi-dl-row">
          <dt>Kategorie</dt>
          <dd>{item.category}</dd>
        </div>
        <div className="fi-dl-row">
          <dt>Größe</dt>
          <dd>{item.size || "—"}</dd>
        </div>
        <div className="fi-dl-row">
          <dt>Zustand</dt>
          <dd><span className="fi-cond-large"><ConditionBadge condition={item.condition} /></span></dd>
        </div>
        <div className="fi-dl-row">
          <dt>Notizen</dt>
          <dd className="fi-dd-multiline">{item.notes || "—"}</dd>
        </div>
        {session && (
          <div className="fi-dl-row" style={{ gridColumn: "1 / -1" }}>
            <dt>Aktuell ausgeliehen</dt>
            <dd>
              <button type="button" className="fi-link-block" onClick={() => onOpenSession(session)}>
                <strong style={{ fontWeight: 700 }}>{borrower?.name}</strong>
                {" · "}{session.anlass}
                {" · seit "}{db.fmtDate(session.opened_at)}
              </button>
            </dd>
          </div>
        )}
      </dl>

      <section>
        <SectionLabel>Zustand markieren</SectionLabel>
        <div className="fi-mark-grid" style={{ marginTop: 10 }}>
          {[
            { key: "new",  cls: "neu", label: "Neu" },
            { key: "good", cls: "gut", label: "Gut" },
            { key: "fair", cls: "akz", label: "Akzeptabel" },
            { key: "poor", cls: "sch", label: "Schlecht" },
          ].map((c) => (
            <button
              key={c.key}
              type="button"
              className={`fi-mark-btn fi-mark-btn--${c.cls} ${item.condition === c.key ? "is-selected" : ""}`}
              onClick={() => onMarkCondition?.(c.key)}
            >
              {c.label}
            </button>
          ))}
        </div>
      </section>

      <p className="fi-help">
        <TextLink onClick={onBack}>← Zur Suche</TextLink>
      </p>
    </article>
  );
};

/* ============================================================
   Material create — items/templates/items/item_create.html
   ============================================================ */
window.ItemCreateScreen = function ItemCreateScreen({ db, onCreated }) {
  const [category, setCategory] = useState("Florett");
  const [size, setSize] = useState("");
  const [condition, setCondition] = useState("good");
  const [notes, setNotes] = useState("");
  const [aliases, setAliases] = useState([{ code: "" }]);
  const [errors, setErrors] = useState({});      // { alias-1: "...", ... }
  const [formError, setFormError] = useState("");

  function setAlias(i, value) {
    const next = aliases.slice();
    next[i] = { code: value };
    setAliases(next);
    if (errors[`alias-${i}`]) {
      const ne = { ...errors }; delete ne[`alias-${i}`]; setErrors(ne);
    }
  }

  function addAlias() {
    setAliases((a) => [...a, { code: "" }]);
  }

  function validate() {
    const ne = {};
    const cleaned = aliases.map((a) => a.code.trim().toUpperCase());
    const seen = new Map();
    cleaned.forEach((code, i) => {
      if (!code) return;
      if (seen.has(code)) {
        ne[`alias-${i}`] = `'${code}' ist mehrfach im Formular angegeben.`;
      } else seen.set(code, i);
      const conflict = db.findByCode(code);
      if (conflict) {
        ne[`alias-${i}`] = `'${code}' ist bereits ein Code für ${conflict.aliases.find(a => a.is_canonical)?.code ?? `Item #${conflict.id}`}.`;
      }
    });
    if (!cleaned.some(Boolean)) {
      ne[`alias-0`] = "Bitte mindestens einen Code angeben.";
    }
    return ne;
  }

  function submit(e) {
    e.preventDefault();
    const ne = validate();
    setErrors(ne);
    if (Object.keys(ne).length) {
      setFormError("");
      return;
    }
    const item = db.create({
      category, size, condition, notes,
      aliases: aliases
        .map((a, i) => ({ code: a.code.trim().toUpperCase(), is_canonical: i === 0 }))
        .filter((a) => a.code),
    });
    onCreated(item);
  }

  return (
    <>
      <H1>Material hinzufügen</H1>
      <form className="fi-form" onSubmit={submit} noValidate>
        {formError && <FormError>{formError}</FormError>}
        <div className="fi-field-stack">
          <Field label="Kategorie" required id="ic-cat">
            <Select id="ic-cat" value={category} onChange={setCategory}>
              {db.categories.map((c) => <option key={c}>{c}</option>)}
            </Select>
          </Field>
          <Field label="Größe" id="ic-size">
            <Input id="ic-size" value={size} onChange={setSize} placeholder="S / M / L / 5 / …" />
          </Field>
          <Field label="Zustand" id="ic-cond">
            <Select id="ic-cond" value={condition} onChange={setCondition}>
              <option value="new">Neu</option>
              <option value="good">Gut</option>
              <option value="fair">Akzeptabel</option>
              <option value="poor">Schlecht</option>
            </Select>
          </Field>
          <Field label="Notizen" id="ic-notes">
            <Textarea id="ic-notes" value={notes} onChange={setNotes} />
          </Field>
        </div>

        <fieldset className="fi-fieldset">
          <legend className="fi-legend">Codes</legend>
          {aliases.map((a, i) => (
            <div key={i} className="fi-field">
              <label className="fi-label-sm" htmlFor={`ic-alias-${i}`}>
                {i === 0 ? "Hauptbezeichnung" : "Weiterer Code"}
              </label>
              <Input
                id={`ic-alias-${i}`}
                value={a.code}
                onChange={(v) => setAlias(i, v)}
                hasError={!!errors[`alias-${i}`]}
                autoFocus={i === 0}
              />
              {errors[`alias-${i}`] && <p className="fi-error-inline">{errors[`alias-${i}`]}</p>}
            </div>
          ))}
          <LinkButton onClick={addAlias}>+ Weiteren Code hinzufügen</LinkButton>
        </fieldset>

        <PrimaryButton type="submit" onClick={submit}>Hinzufügen</PrimaryButton>
      </form>
    </>
  );
};

/* ============================================================
   Not found — 404.html
   ============================================================ */
/* ============================================================
   Verleih home — three tabs:
   - Meine Ausleihen (eigene offene + abgeschlossene)
   - Alle offenen (vereinsweit, Auswahl für Rückgabe)
   - Verlauf (alle geschlossenen)
   ============================================================ */
window.VerleihHomeScreen = function VerleihHomeScreen({ db, currentUser, onStartNew, onOpenSession, onCheckIn }) {
  const [tab, setTab] = useState("mine");
  const myOpen = db.openSessionsForUser(currentUser.id);
  const myClosed = db.closedSessionsForUser(currentUser.id);
  const allOpen = db.openSessionsAll();

  return (
    <>
      <H1>Verleih</H1>

      <div className="fi-tabs">
        <button type="button" className={`fi-tab ${tab === "mine" ? "is-active" : ""}`} onClick={() => setTab("mine")}>
          Meine ({myOpen.length})
        </button>
        <button type="button" className={`fi-tab ${tab === "all" ? "is-active" : ""}`} onClick={() => setTab("all")}>
          Alle offenen ({allOpen.length})
        </button>
        <button type="button" className={`fi-tab ${tab === "history" ? "is-active" : ""}`} onClick={() => setTab("history")}>
          Verlauf
        </button>
      </div>

      {tab === "mine" && (
        <>
          {myOpen.length === 0 && myClosed.length === 0 ? (
            <p className="fi-body" style={{ color: "var(--fg-subtle)" }}>
              Du hast aktuell keine Ausleihen. Tippe auf <strong>+ Neue Ausleihe</strong>, um zu starten.
            </p>
          ) : (
            <>
              {myOpen.length > 0 && (
                <>
                  <SectionLabel>Offen</SectionLabel>
                  <SessionList sessions={myOpen} db={db} onOpenSession={onOpenSession} mine />
                </>
              )}
              {myClosed.length > 0 && (
                <>
                  <SectionLabel>Abgeschlossen</SectionLabel>
                  <SessionList sessions={myClosed} db={db} onOpenSession={onOpenSession} mine />
                </>
              )}
            </>
          )}
        </>
      )}

      {tab === "all" && (
        allOpen.length === 0 ? (
          <p className="fi-body" style={{ color: "var(--fg-subtle)" }}>
            Aktuell ist nichts ausgeliehen.
          </p>
        ) : (
          <SessionList
            sessions={allOpen}
            db={db}
            currentUser={currentUser}
            onOpenSession={onOpenSession}
            onCheckIn={onCheckIn} />
        )
      )}

      {tab === "history" && (
        <SessionList
          sessions={myClosed}
          db={db}
          onOpenSession={onOpenSession}
          mine />
      )}

      <StickyAction>
        <PrimaryButton hero onClick={onStartNew}>+ Neue Ausleihe</PrimaryButton>
      </StickyAction>
    </>
  );
};

/* ============================================================
   SessionList — list of session "row" cards
   ============================================================ */
window.SessionList = function SessionList({ sessions, db, currentUser, onOpenSession, onCheckIn, mine }) {
  return (
    <ul className="fi-session-list">
      {sessions.map((s) => {
        const borrower = db.memberById(s.borrower_id);
        const total = s.items.length;
        const open = s.items.filter((si) => !si.returned_at).length;
        const overdue = open > 0 && (new Date() - new Date(s.opened_at)) > 14 * 24 * 60 * 60 * 1000;
        const isMine = currentUser?.id === s.borrower_id;
        const canCheckIn = onCheckIn && !isMine && open > 0;

        return (
          <li key={s.id} className="fi-session-row">
            <button type="button" className="fi-session-meta" onClick={() => onOpenSession(s)}>
              <div className="fi-session-title-row">
                <span className="fi-session-anlass">{s.anlass}</span>
                {open === 0
                  ? <LoanStatePill state="returned" />
                  : <LoanStatePill state={overdue ? "overdue" : "active"} />}
              </div>
              <div className="fi-session-sub">
                {mine ? db.fmtDate(s.opened_at) : `${borrower?.name} · ${db.fmtDate(s.opened_at)}`}
                {" · "}{open}/{total} offen
              </div>
            </button>
            {canCheckIn && (
              <SecondaryButton onClick={() => onCheckIn(s)}>Rückgabe prüfen</SecondaryButton>
            )}
          </li>
        );
      })}
    </ul>
  );
};

/* ============================================================
   New session — Anlass + Datum
   ============================================================ */
window.NewSessionScreen = function NewSessionScreen({ currentUser, onConfirm, onCancel }) {
  const [anlass, setAnlass] = useState("");
  const [error, setError] = useState("");

  function submit(e) {
    e.preventDefault();
    if (!anlass.trim()) { setError("Bitte einen Anlass angeben."); return; }
    onConfirm({ anlass: anlass.trim() });
  }

  return (
    <>
      <H1>Neue Ausleihe</H1>
      <p className="fi-body" style={{ color: "var(--fg-subtle)", marginBottom: 16 }}>
        Du leihst aus als <strong style={{ color: "var(--fg-default)", fontWeight: 700 }}>{currentUser.name}</strong>.
      </p>

      <form className="fi-form fi-form--narrow" onSubmit={submit} noValidate>
        <Field label="Anlass" required id="ns-anlass" error={error}>
          <Input id="ns-anlass" value={anlass} onChange={setAnlass} placeholder="z. B. Turnier Hannover · 24. Mai" autoFocus />
        </Field>

      <div className="fi-action-grid" style={{ marginTop: 24 }}>
        <SecondaryButton onClick={onCancel}>Abbrechen</SecondaryButton>
        <PrimaryButton hero type="submit" onClick={submit}>Weiter</PrimaryButton>
      </div>
      </form>
    </>
  );
};

/* ============================================================
   Add item by fuzzy code search — narrowing-tiles pattern.
   - >6 candidates → just show "N Materialien — weiter tippen"
   - ≤6 candidates → tiles with category icon + code
   ============================================================ */
window.AddItemSearchScreen = function AddItemSearchScreen({ db, session, onAdd, onDone }) {
  const [q, setQ] = useState("");
  const matches = useMemo(() => {
    if (!q.trim()) return [];
    return db.fuzzyMatches(q).filter((it) => !db.isOnLoan(it));
  }, [q]);
  const TILE_THRESHOLD = 6;

  const inSession = session.items.length;

  function addAndClear(it) {
    onAdd(it);
    setQ("");
  }

  return (
    <>
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 16, marginBottom: 8, flexWrap: "wrap" }}>
        <H1>Material hinzufügen</H1>
        <span className="fi-counter">{inSession} im Korb</span>
      </header>
      <p className="fi-body" style={{ color: "var(--fg-subtle)", marginBottom: 20 }}>
        Ausleihe: <strong style={{ color: "var(--fg-default)", fontWeight: 700 }}>{session.anlass}</strong>
      </p>

      <Field label="Code tippen" id="add-code">
        <input
          id="add-code"
          className="fi-input fi-input--code"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          autoFocus
          placeholder="W, 96/3, …"
          autoCapitalize="characters"
          autoCorrect="off"
          spellCheck={false}
        />
      </Field>

      <div style={{ marginTop: 24 }}>
        {!q.trim() ? (
          <p className="fi-body" style={{ color: "var(--fg-subtle)" }}>
            Tippe einzelne Zeichen des Codes — passende Materialien erscheinen als Kacheln, sobald die Auswahl klein genug ist.
          </p>
        ) : matches.length === 0 ? (
          <p className="fi-error-inline">Kein verfügbares Material gefunden.</p>
        ) : matches.length > TILE_THRESHOLD ? (
          <div className="fi-counter-large">
            <span className="fi-counter-num">{matches.length}</span>
            <span className="fi-counter-cap">Materialien · weiter tippen</span>
          </div>
        ) : (
          <ul className="fi-tile-grid">
            {matches.map((it) => {
              const code = db.canonicalCode(it);
              return (
                <li key={it.id}>
                  <button type="button" className="fi-tile" onClick={() => addAndClear(it)}>
                    <CategoryIcon category={it.category} size={36} />
                    <span className="fi-tile-cat">{it.category}</span>
                    <span className="fi-tile-code">{code}</span>
                  </button>
                </li>
              );
            })}
          </ul>
        )}
      </div>

      <StickyAction>
        <SecondaryButton onClick={onDone}>
          {`Fertig — Korb ansehen (${inSession})`}
        </SecondaryButton>
      </StickyAction>
    </>
  );
};

/* ============================================================
   Session view — list of items in current Ausleihe
   ============================================================ */
window.SessionScreen = function SessionScreen({ db, session, currentUser, onAddMore, onClose, onCheckIn, onBack }) {
  const borrower = db.memberById(session.borrower_id);
  const isMine = currentUser.id === session.borrower_id;
  const openCount = session.items.filter((si) => !si.returned_at).length;
  const totalCount = session.items.length;
  const isOpen = !session.closed_at;
  const overdue = openCount > 0 && (new Date() - new Date(session.opened_at)) > 14 * 24 * 60 * 60 * 1000;

  return (
    <article className="fi-article">
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 16, flexWrap: "wrap" }}>
        <div>
          <H1>{session.anlass}</H1>
          <p className="fi-help" style={{ marginTop: 6, color: "var(--fg-subtle)" }}>
            {borrower?.name} · geöffnet {db.fmtDateLong(session.opened_at)}
          </p>
        </div>
        {openCount === 0
          ? <LoanStatePill state="returned" />
          : <LoanStatePill state={overdue ? "overdue" : "active"} />}
      </header>

      <section>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
          <SectionLabel>Materialien · {openCount}/{totalCount} offen</SectionLabel>
        </div>
        {session.items.length === 0 ? (
          <p className="fi-body" style={{ color: "var(--fg-subtle)", marginTop: 10 }}>
            Noch nichts hinzugefügt. Tippe auf <strong>+ Material hinzufügen</strong>.
          </p>
        ) : (
          <ul className="fi-session-items">
            {session.items.map((si) => {
              const item = db.itemById(si.item_id);
              const code = db.canonicalCode(item);
              const witness = si.returned_by ? db.memberById(si.returned_by) : null;
              return (
                <li key={si.item_id} className={`fi-session-item ${si.returned_at ? "is-returned" : ""}`}>
                  <CategoryIcon category={item.category} size={28} />
                  <div className="fi-session-item-meta">
                    <div className="fi-session-item-code">{code}</div>
                    <div className="fi-session-item-cat">
                      {item.category}{item.size ? ` · ${item.size}` : ""}
                    </div>
                  </div>
                  {si.returned_at ? (
                    <div className="fi-session-item-returned">
                      <LoanStatePill state="returned" />
                      <div className="fi-session-item-witness">
                        zurück am {db.fmtDate(si.returned_at)} · best. von {witness?.name}
                      </div>
                    </div>
                  ) : (
                    <LoanStatePill state={overdue ? "overdue" : "active"} />
                  )}
                </li>
              );
            })}
          </ul>
        )}
      </section>

      <section>
        {isOpen && isMine && totalCount > 0 && (
          <SecondaryButton onClick={onClose}>Ausleihe abschließen</SecondaryButton>
        )}
        {!isMine && openCount === 0 && (
          <p className="fi-help" style={{ color: "var(--fg-subtle)" }}>
            Diese Ausleihe ist vollständig zurückgegeben.
          </p>
        )}
      </section>

      <p className="fi-help">
        <TextLink onClick={onBack}>← Zurück zum Verleih</TextLink>
      </p>

      {(isOpen && isMine) || (!isMine && openCount > 0) ? (
        <StickyAction>
          {isOpen && isMine && (
            <PrimaryButton hero onClick={onAddMore}>+ Material hinzufügen</PrimaryButton>
          )}
          {!isMine && openCount > 0 && (
            <PrimaryButton hero onClick={onCheckIn}>Rückgabe prüfen</PrimaryButton>
          )}
        </StickyAction>
      ) : null}
    </article>
  );
};

/* ============================================================
   Check-in (four-eyes) — partial return allowed.
   Borrower may NOT confirm; only a different signed-in member.
   ============================================================ */
window.CheckInScreen = function CheckInScreen({ db, session, currentUser, onConfirm, onCancel }) {
  const borrower = db.memberById(session.borrower_id);
  const isSelf = currentUser.id === session.borrower_id;
  const openItems = session.items.filter((si) => !si.returned_at);
  const [checked, setChecked] = useState(() => new Set(openItems.map((si) => si.item_id)));

  function toggle(itemId) {
    setChecked((s) => {
      const n = new Set(s);
      if (n.has(itemId)) n.delete(itemId); else n.add(itemId);
      return n;
    });
  }

  const checkedCount = checked.size;
  const totalOpen = openItems.length;

  return (
    <>
      <H1>Rückgabe prüfen</H1>

      <div className="fi-fourEyes-banner">
        <div className="fi-fourEyes-text">
          <strong>Vier-Augen-Prinzip.</strong>
          {isSelf
            ? <> Du kannst deine eigene Rückgabe nicht bestätigen. Bitte ein anderes Vereinsmitglied, die Rückgabe an diesem Gerät zu bestätigen.</>
            : <> Du bestätigst als zweite Person die Rückgabe von <strong>{borrower?.name}</strong>. Dein Name wird im Log mit aufgeführt.</>}
        </div>
      </div>

      <section style={{ marginTop: 20 }}>
        <SectionLabel>Materialien · {checkedCount}/{totalOpen} markiert</SectionLabel>
        {openItems.length === 0 ? (
          <p className="fi-body" style={{ color: "var(--fg-subtle)" }}>Nichts zur Rückgabe offen.</p>
        ) : (
          <ul className="fi-checkin-list">
            {openItems.map((si) => {
              const item = db.itemById(si.item_id);
              const code = db.canonicalCode(item);
              const isChecked = checked.has(si.item_id);
              return (
                <li key={si.item_id}>
                  <button
                    type="button"
                    className={`fi-checkin-row ${isChecked ? "is-checked" : ""}`}
                    onClick={() => toggle(si.item_id)}
                    disabled={isSelf}
                  >
                    <span className="fi-checkbox" aria-hidden>
                      {isChecked ? "✓" : ""}
                    </span>
                    <CategoryIcon category={item.category} size={28} />
                    <div className="fi-checkin-meta">
                      <div className="fi-checkin-code">{code}</div>
                      <div className="fi-checkin-cat">{item.category}{item.size ? ` · ${item.size}` : ""}</div>
                    </div>
                  </button>
                </li>
              );
            })}
          </ul>
        )}
      </section>

      {checkedCount > 0 && checkedCount < totalOpen && (
        <p className="fi-help" style={{ marginTop: 12, color: "var(--fg-subtle)" }}>
          Nicht markierte Materialien bleiben offen. Die Ausleihe wird im Log als Teilrückgabe vermerkt.
        </p>
      )}

      <StickyAction>
        <PrimaryButton
          hero
          disabled={isSelf || checkedCount === 0}
          onClick={() => onConfirm([...checked])}
        >
          {checkedCount === totalOpen
            ? "Vollständige Rückgabe bestätigen"
            : `Rückgabe bestätigen (${checkedCount}/${totalOpen})`}
        </PrimaryButton>
        <SecondaryButton onClick={onCancel}>Abbrechen</SecondaryButton>
      </StickyAction>
    </>
  );
};

window.NotFoundScreen = function NotFoundScreen({ onBack }) {
  return (
    <div className="fi-space-y">
      <H1>Gegenstand nicht gefunden</H1>
      <p className="fi-body" style={{ color: "#374151" }}>
        Der gesuchte Gegenstand existiert nicht oder wurde entfernt.
      </p>
      <p><TextLink onClick={onBack}>Zur Suche</TextLink></p>
    </div>
  );
};
