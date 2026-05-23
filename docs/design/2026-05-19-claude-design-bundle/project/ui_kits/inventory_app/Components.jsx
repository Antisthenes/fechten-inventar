/**
 * UI Kit — Fechten-Inventar (Inventory app)
 *
 * Components mirror app/templates/**.html in the Django repo.
 * Every component is purely visual: no real network, no auth.
 * Composed by index.html as a click-through prototype.
 */

const { useState, useMemo, createContext, useContext } = React;

/* ============================================================
   Atomic primitives
   ============================================================ */

window.AppBar = function AppBar({ active, signedIn, currentUser, onNavigate }) {
  return (
    <header className="fi-appbar">
      <div className="fi-appbar-inner">
        <a className="fi-brand" href="#" onClick={(e) => { e.preventDefault(); onNavigate("lookup"); }}>
          Fechten-Inventar
        </a>
        {signedIn && currentUser && (
          <button
            type="button"
            className="fi-nav-user"
            title={currentUser.name}
            onClick={() => onNavigate("logout")}
            aria-label={`${currentUser.name} — abmelden`}
          >
            {currentUser.name.split(" ").map(s => s[0]).join("").slice(0, 2)}
          </button>
        )}
      </div>
    </header>
  );
};

/**
 * BottomTabBar — the primary navigation surface on mobile.
 * Sticky at viewport bottom; includes safe-area padding so it
 * sits above the iOS home indicator.
 */
window.BottomTabBar = function BottomTabBar({ active, onNavigate }) {
  const verleihActive = ["verleih", "verleih_new", "verleih_add", "session", "checkin"].includes(active);
  const lookupActive  = ["lookup", "detail"].includes(active);
  const createActive  = active === "create";

  const tab = (key, label, icon, isActive) => (
    <button
      type="button"
      className={`fi-tab-btn ${isActive ? "is-active" : ""}`}
      onClick={() => onNavigate(key)}
      aria-current={isActive ? "page" : undefined}
    >
      <span className="fi-tab-icon" aria-hidden>{icon}</span>
      <span className="fi-tab-label">{label}</span>
    </button>
  );

  return (
    <nav className="fi-tabbar" aria-label="Hauptnavigation">
      {tab("lookup", "Suchen", (
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" width="26" height="26">
          <circle cx="11" cy="11" r="7" />
          <line x1="16" y1="16" x2="21" y2="21" />
        </svg>
      ), lookupActive)}
      {tab("verleih", "Verleih", (
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" width="26" height="26">
          <path d="M4 9 L 8 5 L 8 8 H 18 V 10 H 8 V 13 Z" />
          <path d="M20 15 L 16 19 L 16 16 H 6 V 14 H 16 V 11 Z" />
        </svg>
      ), verleihActive)}
      {tab("create", "Hinzufügen", (
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" width="26" height="26">
          <line x1="12" y1="5" x2="12" y2="19" />
          <line x1="5" y1="12" x2="19" y2="12" />
        </svg>
      ), createActive)}
    </nav>
  );
};

/**
 * StickyAction — wraps screen-level primary CTA(s) into a bar
 * pinned to the bottom of the viewport (above the tab bar) so
 * the user's thumb always finds the action without scrolling.
 */
window.StickyAction = function StickyAction({ children }) {
  return (
    <div className="fi-sticky-action">
      <div className="fi-sticky-action-inner">{children}</div>
    </div>
  );
};

window.PageShell = function PageShell({ children }) {
  return <main className="fi-main">{children}</main>;
};

window.H1 = function H1({ children, size = "form" }) {
  return <h1 className={`fi-h1 fi-h1--${size}`}>{children}</h1>;
};

window.Field = function Field({ label, required, error, children, id }) {
  return (
    <div className="fi-field">
      <label className="fi-label" htmlFor={id}>
        {label}{required ? " *" : ""}
      </label>
      {children}
      {error && <p className="fi-error-inline">{error}</p>}
    </div>
  );
};

window.Input = function Input({ id, value, onChange, type = "text", autoFocus, hasError, placeholder, ...rest }) {
  return (
    <input
      id={id}
      type={type}
      autoFocus={autoFocus}
      placeholder={placeholder}
      className={`fi-input ${hasError ? "fi-input--error" : ""}`}
      value={value ?? ""}
      onChange={onChange ? (e) => onChange(e.target.value) : undefined}
      {...rest}
    />
  );
};

window.Select = function Select({ id, value, onChange, children }) {
  return (
    <select
      id={id}
      className="fi-input fi-select"
      value={value}
      onChange={(e) => onChange?.(e.target.value)}
    >
      {children}
    </select>
  );
};

window.Textarea = function Textarea({ id, value, onChange, rows = 3 }) {
  return (
    <textarea
      id={id}
      rows={rows}
      className="fi-input"
      value={value ?? ""}
      onChange={(e) => onChange?.(e.target.value)}
    />
  );
};

window.PrimaryButton = function PrimaryButton({ children, onClick, type = "button", disabled, hero }) {
  return (
    <button type={type} className={`fi-btn-primary ${hero ? "fi-btn-primary--hero" : ""}`} onClick={onClick} disabled={disabled}>
      {children}
    </button>
  );
};

window.SecondaryButton = function SecondaryButton({ children, onClick, type = "button", danger }) {
  return (
    <button type={type} className={`fi-btn-secondary ${danger ? "fi-btn-secondary--danger" : ""}`} onClick={onClick}>
      {children}
    </button>
  );
};

window.LinkButton = function LinkButton({ children, onClick, type = "button" }) {
  return (
    <button type={type} className="fi-btn-link" onClick={onClick}>{children}</button>
  );
};

window.TextLink = function TextLink({ children, onClick, href = "#" }) {
  return (
    <a className="fi-link" href={href} onClick={(e) => { e.preventDefault(); onClick?.(); }}>
      {children}
    </a>
  );
};

window.FormError = function FormError({ children }) {
  return <div className="fi-form-error">{children}</div>;
};

window.AliasPill = function AliasPill({ code, canonical }) {
  return (
    <li className={`fi-alias-pill ${canonical ? "is-canonical" : ""}`}>
      {code}{canonical ? <span className="fi-star"> ★</span> : null}
    </li>
  );
};

window.ConditionBadge = function ConditionBadge({ condition }) {
  const map = {
    new:  { label: "Neu",        cls: "neu" },
    good: { label: "Gut",        cls: "gut" },
    fair: { label: "Akzeptabel", cls: "akz" },
    poor: { label: "Schlecht",   cls: "sch" },
  };
  const c = map[condition] ?? map.good;
  return (
    <span className={`fi-cond fi-cond--${c.cls}`}>
      <span className="fi-cond-dot" />{c.label}
    </span>
  );
};

window.LoanStatePill = function LoanStatePill({ state }) {
  const map = {
    active:   { label: "Ausgeliehen", cls: "active" },
    returned: { label: "Zurück",      cls: "returned" },
    overdue:  { label: "Überfällig",  cls: "overdue" },
  };
  const s = map[state] ?? map.active;
  return <span className={`fi-loan-state fi-loan-state--${s.cls}`}>{s.label}</span>;
};

window.SectionLabel = function SectionLabel({ children }) {
  return <h2 className="fi-section-label">{children}</h2>;
};
