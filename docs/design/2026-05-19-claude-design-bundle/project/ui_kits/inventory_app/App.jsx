/**
 * App shell — wires every screen together as a click-through prototype.
 *
 * Domain (extended for the session-based lending flow):
 *
 *   Material     — one physical piece of gear (was "Item" in code,
 *                  stays Item.* in the model, but UI says Material).
 *   Ausleihe     — a LoanSession: { borrower, anlass, opened_at,
 *                  closed_at?, items: [{ item_id, returned_at?,
 *                  returned_with?, returned_by? }] }
 *
 *   A person can have multiple open Ausleihen, distinguished by
 *   Anlass + date. Items are added one-by-one via fuzzy search.
 *   Returns follow the four-eyes principle: a different signed-in
 *   member must confirm. Partial returns are allowed; missing
 *   items keep the Ausleihe open with returned_at = null.
 */

const { useState, useMemo } = React;

const MEMBERS = [
  { id: "u-1", name: "Mara Lindqvist" },
  { id: "u-2", name: "Jonas Becker" },
  { id: "u-3", name: "Sophie Adler" },
  { id: "u-4", name: "Felix Wagner" },
  { id: "u-5", name: "Hanna Petrov" },
  { id: "u-6", name: "Tomás Ruiz" },
];

function fmtDate(d) {
  return d.toLocaleDateString("de-DE", { day: "2-digit", month: "short" });
}
function fmtDateLong(d) {
  return d.toLocaleDateString("de-DE", { day: "2-digit", month: "long", year: "numeric" });
}
function fmtTime(d) {
  return d.toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" });
}

function useDb() {
  const [items, setItems] = useState(() => [
    { id: 1, category: "Florett", size: "5", condition: "good",
      notes: "Lager auf der Bank, Klinge neu (Mai 2026).",
      aliases: [{ code: "W-12", is_canonical: true }, { code: "WAFFE-12", is_canonical: false }] },
    { id: 2, category: "Maske", size: "M", condition: "fair",
      notes: "Polster sollte gewechselt werden.",
      aliases: [{ code: "M-04", is_canonical: true }] },
    { id: 3, category: "Jacke", size: "96/3", condition: "good", notes: "",
      aliases: [{ code: "J-96/3", is_canonical: true }] },
    { id: 4, category: "Hose", size: "96/3", condition: "good", notes: "",
      aliases: [{ code: "H-96/3", is_canonical: true }] },
    { id: 5, category: "Hose", size: "96/13", condition: "good", notes: "",
      aliases: [{ code: "H-96/13", is_canonical: true }] },
    { id: 6, category: "Handschuh", size: "M", condition: "poor",
      notes: "Naht am Daumen — Reparatur ausstehend.",
      aliases: [{ code: "G-02", is_canonical: true }] },
    { id: 7, category: "Florett", size: "0", condition: "new",
      notes: "Neuzugang Mai 2026.",
      aliases: [{ code: "W-21", is_canonical: true }] },
    { id: 8, category: "Plastron", size: "M", condition: "good", notes: "",
      aliases: [{ code: "P-96/3", is_canonical: true }] },
    { id: 9, category: "Maske", size: "S", condition: "good", notes: "",
      aliases: [{ code: "M-91", is_canonical: true }] },
    { id: 10, category: "Degen", size: "5", condition: "good", notes: "",
      aliases: [{ code: "D-19", is_canonical: true }] },
    { id: 11, category: "Jacke", size: "96/13", condition: "good", notes: "",
      aliases: [{ code: "J-96/13", is_canonical: true }] },
    { id: 12, category: "Säbel", size: "5", condition: "fair", notes: "",
      aliases: [{ code: "S-04", is_canonical: true }] },
  ]);

  const today = new Date();
  const d = (n) => new Date(today.getTime() - 1000 * 60 * 60 * 24 * n);

  // LoanSessions. An item is "ausgeliehen" iff it's referenced in
  // a session that has not been closed AND its own returned_at is null.
  const [sessions, setSessions] = useState(() => [
    { id: 1001, borrower_id: "u-2", anlass: "Turnier Hannover",
      opened_at: d(5), closed_at: d(5), // closed for additions but items still out
      items: [
        { item_id: 3, returned_at: null, returned_by: null },   // J-96/3
        { item_id: 4, returned_at: null, returned_by: null },   // H-96/3
        { item_id: 8, returned_at: null, returned_by: null },   // P-96/3
      ] },
    { id: 1002, borrower_id: "u-3", anlass: "Training Mi.",
      opened_at: d(22), closed_at: d(22),
      items: [
        { item_id: 2, returned_at: null, returned_by: null },   // M-04 overdue
      ] },
    { id: 1000, borrower_id: "u-4", anlass: "Stadtmeisterschaft",
      opened_at: d(30), closed_at: d(30),
      items: [
        { item_id: 1, returned_at: d(20), returned_by: "u-1" }, // returned
      ] },
  ]);

  const categories = ["Florett", "Degen", "Säbel", "Maske", "Jacke", "Hose", "Handschuh", "Plastron"];

  const memberById = (id) => MEMBERS.find((m) => m.id === id);
  const itemById   = (id) => items.find((it) => it.id === id);
  const canonicalCode = (item) => item?.aliases.find((a) => a.is_canonical)?.code;

  const findByCode = (code) => items.find((it) => it.aliases.some((a) => a.code === code));

  // Fuzzy search by ALIAS code only. Matches if every typed char
  // appears in some alias of the item, in order, case-insensitive.
  const fuzzyMatches = (query) => {
    const q = (query || "").trim().toUpperCase();
    if (!q) return [];
    const isMatch = (alias) => {
      let i = 0;
      const code = alias.code.toUpperCase();
      for (const ch of code) {
        if (ch === q[i]) i++;
        if (i >= q.length) return true;
      }
      return i >= q.length;
    };
    // Substring is enough; we don't need full fuzzy subsequence for short codes.
    // Use simple includes-after-normalize for the prototype.
    const norm = q.replace(/[^A-Z0-9/]/g, "");
    return items.filter((it) =>
      it.aliases.some((a) => a.code.replace(/[^A-Z0-9/]/g, "").includes(norm))
    );
  };

  // Is this item currently checked out (in any open session, not returned)?
  const isOnLoan = (item) =>
    sessions.some((s) =>
      s.items.some((si) => si.item_id === item.id && !si.returned_at)
    );

  // The session a given item is part of (open), if any
  const activeSessionFor = (item) =>
    sessions.find((s) =>
      s.items.some((si) => si.item_id === item.id && !si.returned_at)
    );

  const openSessionsForUser = (userId) =>
    sessions.filter((s) =>
      s.borrower_id === userId && s.items.some((si) => !si.returned_at)
    );

  const closedSessionsForUser = (userId) =>
    sessions.filter((s) =>
      s.borrower_id === userId && s.items.every((si) => si.returned_at)
    );

  const openSessionsAll = () =>
    sessions.filter((s) => s.items.some((si) => !si.returned_at));

  const create = (data) => {
    const id = Math.max(0, ...items.map((it) => it.id)) + 1;
    const item = { id, ...data };
    setItems((arr) => [...arr, item]);
    return item;
  };

  const startSession = (borrower_id, anlass) => {
    const id = Math.max(1000, ...sessions.map((s) => s.id)) + 1;
    const session = { id, borrower_id, anlass, opened_at: new Date(), closed_at: null, items: [] };
    setSessions((arr) => [...arr, session]);
    return session;
  };

  const addItemToSession = (session, item) => {
    setSessions((arr) => arr.map((s) =>
      s.id === session.id
        ? { ...s, items: [...s.items, { item_id: item.id, returned_at: null, returned_by: null }] }
        : s));
  };

  const closeSession = (session) => {
    setSessions((arr) => arr.map((s) => s.id === session.id ? { ...s, closed_at: new Date() } : s));
  };

  // Four-eyes return — confirm a subset of items returned, by witnessUserId
  const confirmReturn = (session, returningItemIds, witnessUserId) => {
    const now = new Date();
    setSessions((arr) => arr.map((s) => {
      if (s.id !== session.id) return s;
      return {
        ...s,
        items: s.items.map((si) =>
          returningItemIds.includes(si.item_id) && !si.returned_at
            ? { ...si, returned_at: now, returned_by: witnessUserId }
            : si),
      };
    }));
  };

  const markCondition = (item, condition) => {
    setItems((arr) => arr.map((it) => it.id === item.id ? { ...it, condition } : it));
  };

  return {
    items, sessions, categories, members: MEMBERS,
    memberById, itemById, canonicalCode,
    findByCode, fuzzyMatches,
    isOnLoan, activeSessionFor,
    openSessionsForUser, closedSessionsForUser, openSessionsAll,
    create, startSession, addItemToSession, closeSession,
    confirmReturn, markCondition,
    fmtDate, fmtDateLong, fmtTime,
  };
}

function App() {
  const db = useDb();
  const [route, setRoute] = useState({ name: "login" });
  const [currentItem, setCurrentItem] = useState(null);
  const [currentSessionId, setCurrentSessionId] = useState(null);
  const [signedIn, setSignedIn] = useState(false);
  const [currentUser, setCurrentUser] = useState(MEMBERS[0]);

  function navigate(name) {
    if (name === "logout") { setSignedIn(false); setRoute({ name: "login" }); return; }
    setRoute({ name });
  }

  function login(user) {
    setCurrentUser(user ?? MEMBERS[0]);
    setSignedIn(true);
    setRoute({ name: "lookup" });
  }

  function openItem(item) {
    const live = db.items.find((it) => it.id === item.id) ?? item;
    setCurrentItem(live);
    setRoute({ name: "detail" });
  }

  function openSession(session) {
    setCurrentSessionId(session.id);
    setRoute({ name: "session" });
  }

  function openCheckIn(session) {
    setCurrentSessionId(session.id);
    setRoute({ name: "checkin" });
  }

  // Always reflect any live mutation back into currentItem
  const liveItem = currentItem ? db.items.find((it) => it.id === currentItem.id) : null;
  const currentSession = currentSessionId ? db.sessions.find((s) => s.id === currentSessionId) : null;
  const activeSessionForItem = liveItem ? db.activeSessionFor(liveItem) : null;

  let view = null;
  switch (route.name) {
    case "login":
      view = <LoginScreen
        members={MEMBERS}
        onLogin={(user) => login(user)}
        onGoSignup={() => setRoute({ name: "signup" })} />;
      break;
    case "signup":
      view = <SignupScreen onSignup={() => setRoute({ name: "signup_pending" })} onGoLogin={() => setRoute({ name: "login" })} />;
      break;
    case "signup_pending":
      view = <SignupPendingScreen onGoLogin={() => setRoute({ name: "login" })} />;
      break;
    case "lookup":
      view = <LookupScreen db={db} onFound={openItem} />;
      break;
    case "detail":
      view = liveItem
        ? <ItemDetailScreen
            item={liveItem}
            session={activeSessionForItem}
            db={db}
            onBack={() => setRoute({ name: "lookup" })}
            onMarkCondition={(c) => db.markCondition(liveItem, c)}
            onOpenSession={openSession}
          />
        : <NotFoundScreen onBack={() => setRoute({ name: "lookup" })} />;
      break;
    case "create":
      view = <ItemCreateScreen db={db} onCreated={openItem} />;
      break;

    // ---- Verleih flow ----
    case "verleih":
      view = <VerleihHomeScreen
        db={db}
        currentUser={currentUser}
        onStartNew={() => setRoute({ name: "verleih_new" })}
        onOpenSession={openSession}
        onCheckIn={openCheckIn} />;
      break;
    case "verleih_new":
      view = <NewSessionScreen
        currentUser={currentUser}
        onConfirm={({ anlass }) => {
          const s = db.startSession(currentUser.id, anlass);
          setCurrentSessionId(s.id);
          setRoute({ name: "verleih_add" });
        }}
        onCancel={() => setRoute({ name: "verleih" })} />;
      break;
    case "verleih_add":
      view = currentSession ? (
        <AddItemSearchScreen
          db={db}
          session={currentSession}
          onAdd={(item) => db.addItemToSession(currentSession, item)}
          onDone={() => setRoute({ name: "session" })} />
      ) : null;
      break;
    case "session":
      view = currentSession ? (
        <SessionScreen
          db={db}
          session={currentSession}
          currentUser={currentUser}
          onAddMore={() => setRoute({ name: "verleih_add" })}
          onClose={() => db.closeSession(currentSession)}
          onCheckIn={() => setRoute({ name: "checkin" })}
          onBack={() => setRoute({ name: "verleih" })} />
      ) : null;
      break;
    case "checkin":
      view = currentSession ? (
        <CheckInScreen
          db={db}
          session={currentSession}
          currentUser={currentUser}
          onConfirm={(itemIds) => { db.confirmReturn(currentSession, itemIds, currentUser.id); setRoute({ name: "verleih" }); }}
          onCancel={() => setRoute({ name: "verleih" })} />
      ) : null;
      break;
    default:
      view = null;
  }

  return (
    <div className="fi-root">
      <AppBar active={route.name} signedIn={signedIn} currentUser={currentUser} onNavigate={navigate} />
      <PageShell>{view}</PageShell>
      {signedIn && <BottomTabBar active={route.name} onNavigate={navigate} />}
    </div>
  );
}

const root = ReactDOM.createRoot(document.getElementById("root"));
root.render(<App />);
