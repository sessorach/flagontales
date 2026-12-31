const { useState, useEffect } = React;
const { loadAspects, loadSkills, loadEntries, Markdown, Suit, Prose, Header, Footer, LoadError } = window.FT;

// From the Skills and Aspects chapters. Change these if the caps change there.
const MAX_SKILL = 10;
const MAX_ASPECT = 3;

// From the Making a Character chapter.
const START_XP = 35;
const FREE_ASPECT_LEVELS = 3;
const skillCost = rank => (rank * (rank + 1)) / 2;
const ASPECT_COST = 5;
const KNACK_COST = 2;

// From the Stamina, Willpower and Wounds chapter.
const TRACKS = [["stamina", "Stamina"], ["willpower", "Willpower"]];
const MAX_WOUNDS = 2;
const trackMax = wounds => 7 - 3 * wounds;
const fresh = () => ({ now: trackMax(0), wounds: 0 });

const TABS = [["build", "Builder"], ["aspects", "Aspects"], ["knacks", "Knacks"], ["items", "Items"], ["sheet", "Character sheet"], ["notes", "Notes"]];
const SUITS = ["Clubs", "Hearts", "Diamonds", "Spades"];

/* ── Characters ─────────────────────────────────────────────────────
   Saved in this browser, one list under one key. An Aspect is
   { uid, id, level, note, used }, where id is its ID in aspects.csv,
   note is what you picked for it, and used is how many times you've
   Called it this Scene. A Knack is { uid, id, note } and an item is
   { uid, id, qty, note }, where id is its name in knacks.md or items.md.
   xp is all the Experience they've ever had, spent or not.
   Stamina and Willpower are { now, wounds }. A shared link leaves them out. */
const KEY = "flagontales-characters";
const uid = () => Math.random().toString(36).slice(2, 10);
const blank = () => ({ uid: uid(), name: "", concept: "", skills: {}, professions: [], aspects: [], knacks: [], items: [], notes: "", xp: START_XP, stamina: fresh(), willpower: fresh() });

function loadSaved() {
  try {
    const s = JSON.parse(localStorage.getItem(KEY));
    if (s?.list?.length) return { active: s.active, list: s.list.map(c => ({ ...blank(), ...c })) };
  } catch {}
  return null;
}

const encode = c => btoa(String.fromCharCode(...new TextEncoder().encode(JSON.stringify(c))))
  .replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const clamp = (n, max) => Math.max(0, Math.min(max, Math.floor(Number(n)) || 0));
const str = s => (typeof s === "string" ? s : "");

// A shared link can hold anything, so only take the parts we know, in the shapes we expect.
function decode(s) {
  const bytes = Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/")), ch => ch.charCodeAt(0));
  const c = JSON.parse(new TextDecoder().decode(bytes));
  const list = x => (Array.isArray(x) ? x : []);
  return {
    ...blank(), name: str(c.name), concept: str(c.concept), notes: str(c.notes),
    xp: c.xp === undefined ? START_XP : clamp(c.xp, 9999),
    skills: Object.fromEntries(Object.entries(c.skills || {}).map(([k, v]) => [k, clamp(v, MAX_SKILL)])),
    professions: list(c.professions).map(p => ({ uid: uid(), name: str(p.name), ranks: clamp(p.ranks, MAX_SKILL) })),
    aspects: list(c.aspects).map(a => ({ uid: uid(), id: str(a.id), level: clamp(a.level, MAX_ASPECT) || 1, note: str(a.note), used: 0 })),
    knacks: list(c.knacks).map(k => ({ uid: uid(), id: str(k.id), note: str(k.note) })),
    items: list(c.items).map(i => ({ uid: uid(), id: str(i.id), qty: clamp(i.qty, 99), note: str(i.note) })),
  };
}

function initialState() {
  const saved = loadSaved();
  const shared = location.hash.match(/^#c=([\w-]+)$/);
  if (shared) {
    history.replaceState(null, "", "index.html?tab=sheet");
    try {
      const c = decode(shared[1]);
      return { active: c.uid, list: [...(saved?.list || []), c] };
    } catch { alert("That character link didn't work. It may have been cut off."); }
  }
  if (saved) return saved;
  const c = blank();
  return { active: c.uid, list: [c] };
}

/* ── Small parts ──────────────────────────────────────────────────── */
function Stepper({ value, min = 0, max, onChange, label }) {
  return (
    <div className="stepper">
      <button aria-label={`Lower ${label}`} disabled={value <= min} onClick={() => onChange(value - 1)}>−</button>
      <span>{value}</span>
      <button aria-label={`Raise ${label}`} disabled={value >= max} onClick={() => onChange(value + 1)}>+</button>
    </div>
  );
}

function Chips({ label, options, active, onChange }) {
  if (options.length < 2) return null;
  return (
    <div className="chip-row">
      <span>{label}</span>
      {options.map(o => (
        <button key={o} aria-pressed={active === o} className={`chip${active === o ? " active" : ""}`}
          onClick={() => onChange(active === o ? null : o)}>{o}</button>
      ))}
    </div>
  );
}

function AspectCard({ a, right, children, brief }) {
  return (
    <div className="box aspect">
      <div className="row spread">
        <span className="title">{a.name}</span>
        <div className="row">{right}</div>
      </div>
      {!brief && (
        <div className="tags">
          <span className="tag">{a.when}</span><span className="tag">{a.role}</span><span className="tag">{a.type}</span>
        </div>
      )}
      <p><b>Call this when</b> {a.call}. {a.payoff}</p>
      {!brief && <>
        <Prose text={a.details} className="fluff" />
        <p><b>Counts:</b> {a.counts}</p>
        <p><b>Doesn't count:</b> {a.not}</p>
      </>}
      {children}
    </div>
  );
}

/* A Knack or an item. The builder folds the text up, since some of it is long. */
function EntryCard({ e, right, children, fold }) {
  return (
    <div className="box aspect">
      <div className="row spread">
        <span className="title">{e.name}</span>
        <div className="row">{e.level && <span className="badge">Lv {e.level}</span>}{right}</div>
      </div>
      {e.tags.length > 0 && <div className="tags">{e.tags.map(t => <span key={t} className="tag">{t}</span>)}</div>}
      {fold ? <details><summary>What it does</summary><Markdown text={e.text} /></details> : <Markdown text={e.text} />}
      {e.requires && <p><b>Requires:</b> {e.requires}</p>}
      {children}
    </div>
  );
}

// Look up a saved Knack or item. It might have been renamed or taken out since.
const find = (book, x) => book.entries.find(e => e.id === x.id) ||
  { id: x.id, name: x.id, tags: [], level: null, requires: null, text: "This isn't in the rulebook anymore." };

/* What a character still needs for a Knack. Each part is "Stealth 3", "(Stealth or Trickery) 3", or the
   name of another Knack. "5 ranks in the Skill you fight with" is up to the player, so it's skipped. */
const missingFor = (requires, char) => (requires || "").split(/,\s*(?![^(]*\))/).filter(part => {
  if (!part || /^\d/.test(part)) return false;
  const [, any, one, ranks] = part.match(/^(?:\((.+)\)|(\S+)) (\d+)$/) || [];
  if (!ranks) return !char.knacks.some(k => k.id === part);
  return !(any || one).split(/,?\s+or\s+|,\s*/).some(skill => (char.skills[skill] || 0) >= Number(ranks));
});

/* Skills by suit. With onChange you get steppers, and without it just the numbers. */
function SkillGrid({ skills, char, setSkill, setProfessions }) {
  const edit = !!setSkill;
  const patch = (id, change) => setProfessions(char.professions.map(p => (p.uid === id ? { ...p, ...change } : p)));
  return (
    <div className="suit-grid">
      {SUITS.map(suit => {
        const list = skills.filter(s => s.suit === suit);
        if (!list.length) return null;
        return (
          <div key={suit} className="box">
            <div className="title" style={{ marginBottom: 8 }}><Suit suit={suit} /> {list[0].group}</div>
            <div>
              {list.filter(s => s.name !== "Profession").map(s => (
                <div key={s.name} className="skill-row" title={s.uses}>
                  <span className="grow">{s.name}</span>
                  {edit
                    ? <Stepper label={s.name} value={char.skills[s.name] || 0} max={MAX_SKILL} onChange={n => setSkill(s.name, n)} />
                    : <span className="badge num">{char.skills[s.name] || 0}</span>}
                </div>
              ))}
              {/* You can take as many Professions as you like, each with its own ranks. */}
              {list.some(s => s.name === "Profession") && char.professions.map(p => (
                <div key={p.uid} className="skill-row">
                  {edit ? <>
                    <input className="grow" type="text" aria-label="Profession" placeholder="Profession…" value={p.name}
                      style={{ padding: "3px 8px", fontSize: 14 }} onChange={e => patch(p.uid, { name: e.target.value })} />
                    <Stepper label={p.name || "Profession"} value={p.ranks} max={MAX_SKILL} onChange={n => patch(p.uid, { ranks: n })} />
                    <button className="x" style={{ padding: 0 }} aria-label="Remove Profession"
                      onClick={() => setProfessions(char.professions.filter(q => q !== p))}>✕</button>
                  </> : <>
                    <span className="grow">{p.name || "Profession"}</span><span className="badge num">{p.ranks}</span>
                  </>}
                </div>
              ))}
              {edit && list.some(s => s.name === "Profession") && (
                <button className="btn small" style={{ marginTop: 8 }}
                  onClick={() => setProfessions([...char.professions, { uid: uid(), name: "", ranks: 1 }])}>+ Add Profession</button>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}

/* ── Tabs ─────────────────────────────────────────────────────────── */
function PanelSection({ title, rows, onDrop }) {
  return (
    <>
      <div className="title" style={{ color: "var(--label)", marginTop: 10 }}>{title}</div>
      {!rows.length && <div className="hint">None yet.</div>}
      {rows.map(([id, name, badge]) => (
        <div key={id} className="row spread" style={{ padding: "3px 0", flexWrap: "nowrap", fontSize: 14, color: "var(--body)" }}>
          <span>{name}</span>
          <span className="row" style={{ flexWrap: "nowrap", gap: 4 }}>
            {badge && <span className="badge">{badge}</span>}
            <button className="x" aria-label={`Remove ${name}`} onClick={() => onDrop(id)}>✕</button>
          </span>
        </div>
      ))}
    </>
  );
}

/* What's on the character so far, next to each list on wide screens. */
function BuildPanel({ char, aspects, knacks, items, drop }) {
  return (
    <aside className="panel build-panel">
      <div className="eyebrow">{char.name || "Unnamed hero"}</div>
      <PanelSection title="Aspects" onDrop={id => drop("aspects", id)}
        rows={char.aspects.map(x => [x.uid, (aspects.find(a => a.id === x.id) || missing(x)).name, `Lv ${x.level}`])} />
      <PanelSection title="Knacks" onDrop={id => drop("knacks", id)}
        rows={char.knacks.map(x => [x.uid, x.id, find(knacks, x).level && `Lv ${find(knacks, x).level}`])} />
      <PanelSection title="Items" onDrop={id => drop("items", id)}
        rows={char.items.map(x => [x.uid, x.id, x.qty !== 1 && `×${x.qty}`])} />
    </aside>
  );
}

/* The Knacks and Items pages, which work the same way. */
function EntriesTab({ kind, noun, add, ...shared }) {
  const { char } = shared;
  const { intro, entries } = shared[kind];
  const [search, setSearch] = useState("");
  const [level, setLevel] = useState(null);
  const [group, setGroup] = useState(null);
  const uniq = f => [...new Set(entries.map(f).filter(Boolean))];
  const shown = entries.filter(e =>
    (!level || `Level ${e.level}` === level) && (!group || e.group === group) &&
    [e.name, e.group, e.text, e.requires, ...e.tags].join(" ").toLowerCase().includes(search.toLowerCase()));
  return (
    <div className="page">
      <div className="intro"><Markdown text={intro} /></div>
      <input type="text" aria-label={`Search ${noun}s`} placeholder={`Search ${noun}s…`} value={search}
        onChange={e => setSearch(e.target.value)} style={{ marginBottom: 10 }} />
      <Chips label="Level" options={uniq(e => e.level && `Level ${e.level}`)} active={level} onChange={setLevel} />
      <Chips label="Type" options={uniq(e => e.group)} active={group} onChange={setGroup} />
      <div className="count">{shown.length} {noun}{shown.length === 1 ? "" : "s"}</div>
      <div className="browse-layout">
        <div className="stack">
          {!shown.length && <div className="empty">No {noun}s match those filters.</div>}
          {shown.map(e => {
            const n = char[kind].filter(x => x.id === e.id).reduce((t, x) => t + (x.qty ?? 1), 0);
            const again = kind === "items" || e.tags.includes("Multiple");
            return (
              <EntryCard key={e.id} e={e} right={<>
                {n > 0 && <span className="badge">On your sheet{n > 1 ? ` ×${n}` : ""}</span>}
                {(!n || again) && <button className="btn small" onClick={() => add(e)}>{n ? "+ Add another" : "+ Add"}</button>}
              </>} />
            );
          })}
        </div>
        <BuildPanel {...shared} />
      </div>
    </div>
  );
}

function AspectsTab({ add, ...shared }) {
  const { aspects, char } = shared;
  const [search, setSearch] = useState("");
  const [when, setWhen] = useState(null);
  const [role, setRole] = useState(null);
  const [type, setType] = useState(null);
  const options = k => [...new Set(aspects.map(a => a[k]).filter(Boolean))];
  const shown = aspects.filter(a =>
    (!when || a.when === when) && (!role || a.role === role) && (!type || a.type === type) &&
    Object.values(a).join(" ").toLowerCase().includes(search.toLowerCase()));
  return (
    <div className="page">
      <input type="text" aria-label="Search Aspects" placeholder="Search Aspects…" value={search}
        onChange={e => setSearch(e.target.value)} style={{ marginBottom: 10 }} />
      <Chips label="Works when" options={options("when")} active={when} onChange={setWhen} />
      <Chips label="Role" options={options("role")} active={role} onChange={setRole} />
      <Chips label="Payout" options={options("type")} active={type} onChange={setType} />
      <div className="count">{shown.length} Aspect{shown.length === 1 ? "" : "s"}. X is your Level in the Aspect, and the most Agency it can give you per Scene.</div>
      <div className="browse-layout">
        <div className="stack">
          {!shown.length && <div className="empty">No Aspects match those filters.</div>}
          {shown.map(a => {
            const n = char.aspects.filter(x => x.id === a.id).length;
            return (
              <AspectCard key={a.id} a={a} right={<>
                {n > 0 && <span className="badge">On your sheet{n > 1 ? ` ×${n}` : ""}</span>}
                <button className="btn small" onClick={() => add(a.id)}>{n ? "+ Add another" : "+ Add"}</button>
              </>} />
            );
          })}
        </div>
        <BuildPanel {...shared} />
      </div>
    </div>
  );
}

function BuildTab({ aspects, knacks, items, skills, char, update, patch, drop, goTo }) {
  const skillXp = [...Object.values(char.skills), ...char.professions.map(p => p.ranks)].reduce((n, r) => n + skillCost(r), 0);
  const levels = char.aspects.reduce((n, a) => n + a.level, 0);
  const aspectXp = Math.max(0, levels - FREE_ASPECT_LEVELS) * ASPECT_COST;
  const knackXp = char.knacks.reduce((n, k) => n + (find(knacks, k).level || 0), 0) * KNACK_COST;
  const left = char.xp - skillXp - aspectXp - knackXp;
  const free = FREE_ASPECT_LEVELS - levels;
  return (
    <div className="page">
      <div className="suit-grid" style={{ marginBottom: 20 }}>
        <label><div className="eyebrow">Character name</div>
          <input type="text" placeholder="Enter a name…" value={char.name} style={{ fontFamily: "var(--display)", fontSize: 17 }}
            onChange={e => update({ name: e.target.value })} /></label>
        <label><div className="eyebrow">Concept</div>
          <input type="text" placeholder="A one-line concept…" value={char.concept}
            onChange={e => update({ concept: e.target.value })} /></label>
      </div>
      <div className="panel row" style={{ gap: 22 }}>
        <label><div className="eyebrow" style={{ margin: 0 }}>Experience</div>
          <input type="number" min="0" max="9999" value={char.xp} style={{ width: 80 }}
            onChange={e => update({ xp: clamp(e.target.value, 9999) })} /></label>
        {[["Skills", skillXp], ["Aspects", aspectXp], ["Knacks", knackXp], ["Left", left]].map(([label, n]) => (
          <div key={label}><div className="eyebrow" style={{ margin: 0 }}>{label}</div>
            <div style={{ fontSize: 22, color: n < 0 ? "var(--red)" : undefined }}>{n}</div></div>
        ))}
        <div className="hint" style={{ flex: "1 1 220px" }}>
          {left < 0 && <>You've spent {-left} more than you have. </>}
          {free > 0
            ? <>You still have {free} free Level{free === 1 ? "" : "s"} of Aspects to pick. </>
            : <>Your first {FREE_ASPECT_LEVELS} Levels of Aspects were free. </>}
          You start with {START_XP} Experience. Raise the total when you gain more.
        </div>
      </div>
      <h2 className="section-title">Skills</h2>
      <SkillGrid skills={skills} char={char}
        setSkill={(k, n) => update({ skills: { ...char.skills, [k]: n } })}
        setProfessions={professions => update({ professions })} />
      <div className="row spread">
        <h2 className="section-title">Aspects</h2>
        <button className="btn" onClick={() => goTo("aspects")}>+ Add Aspects</button>
      </div>
      {!char.aspects.length && <div className="empty">No Aspects yet. Head to the Aspects tab to pick some.</div>}
      <div className="stack">
        {char.aspects.map(x => {
          const a = aspects.find(q => q.id === x.id) || missing(x);
          return (
            <AspectCard key={x.uid} a={a} brief right={<>
              <span className="hint">Level</span>
              <Stepper label={`${a.name} Level`} value={x.level} min={1} max={MAX_ASPECT} onChange={level => patch("aspects", x.uid, { level, used: 0 })} />
              <button className="x" aria-label={`Remove ${a.name}`} onClick={() => drop("aspects", x.uid)}>✕</button>
            </>}>
              <input type="text" aria-label={`${a.name} details`} placeholder="What you picked for it, and what counts…" value={x.note}
                onChange={e => patch("aspects", x.uid, { note: e.target.value })} />
            </AspectCard>
          );
        })}
      </div>
      <div className="row spread">
        <h2 className="section-title">Knacks</h2>
        <button className="btn" onClick={() => goTo("knacks")}>+ Add Knacks</button>
      </div>
      {!char.knacks.length && <div className="empty">No Knacks yet. Head to the Knacks tab to pick some.</div>}
      <div className="stack">
        {char.knacks.map(x => {
          const e = find(knacks, x);
          return (
            <EntryCard key={x.uid} e={e} fold right={
              <button className="x" aria-label={`Remove ${e.name}`} onClick={() => drop("knacks", x.uid)}>✕</button>}>
              {missingFor(e.requires, char).map(part => <div key={part} className="warn">You don't have {part} yet.</div>)}
              <input type="text" aria-label={`${e.name} details`} placeholder="Anything you picked for it…" value={x.note}
                onChange={ev => patch("knacks", x.uid, { note: ev.target.value })} />
            </EntryCard>
          );
        })}
      </div>
      <div className="row spread">
        <h2 className="section-title">Items</h2>
        <button className="btn" onClick={() => goTo("items")}>+ Add Items</button>
      </div>
      {!char.items.length && <div className="empty">No items yet. Head to the Items tab to pick some.</div>}
      <div className="stack">
        {char.items.map(x => {
          const e = find(items, x);
          return (
            <EntryCard key={x.uid} e={e} fold right={<>
              <Stepper label={`${e.name} quantity`} value={x.qty} max={99} onChange={qty => patch("items", x.uid, { qty })} />
              <button className="x" aria-label={`Remove ${e.name}`} onClick={() => drop("items", x.uid)}>✕</button>
            </>}>
              <input type="text" aria-label={`${e.name} details`} placeholder="What it is, or what it's good for…" value={x.note}
                onChange={ev => patch("items", x.uid, { note: ev.target.value })} />
            </EntryCard>
          );
        })}
      </div>
    </div>
  );
}

// For a saved Aspect that's since been taken out of the rulebook.
const missing = x => ({ id: x.id, name: "Missing Aspect", call: "it comes back to the rulebook, because it isn't there now", payoff: "", type: "" });

function Track({ name, value, onChange }) {
  const { now, wounds } = value;
  const max = trackMax(wounds);
  const set = n => {
    // Missing 3 or more is a Wound, which lowers the maximum.
    let w = wounds;
    while (n < now && w < MAX_WOUNDS && trackMax(w) - n >= 3) w++;
    onChange({ now: n, wounds: w });
  };
  return (
    <div className="box">
      <div className="row spread">
        <span className="title">{name}</span>
        <div className="row"><Stepper value={now} max={max} label={name} onChange={set} /><span className="hint">of {max}</span></div>
      </div>
      <div className="row spread" style={{ marginTop: 8 }}>
        <span>Wounds</span>
        <Stepper value={wounds} max={MAX_WOUNDS} label={`${name} Wounds`}
          onChange={w => onChange({ now: Math.min(now, trackMax(w)), wounds: w })} />
      </div>
      {now === 0 && <p className="hint">You're out of the Scene.</p>}
    </div>
  );
}

function SheetTab({ aspects, knacks, items, skills, char, patch, update, newScene, newChapter, copyLink, copied }) {
  return (
    <div className="page">
      <div className="row spread" style={{ borderBottom: "0.5px solid var(--line)", paddingBottom: 14, marginBottom: 20 }}>
        <div>
          <div style={{ fontFamily: "var(--display)", fontSize: 28, fontWeight: "bold", color: "var(--gold)" }}>{char.name || "Unnamed hero"}</div>
          {char.concept && <div style={{ fontSize: 15, color: "var(--muted)", fontStyle: "italic", marginTop: 3 }}>{char.concept}</div>}
        </div>
        <div className="row no-print">
          <button className="btn" title="Resets your Aspects, and recovers Stamina and Willpower" onClick={newScene}>New Scene</button>
          <button className="btn" title="A new Scene, and removes your Wounds too" onClick={newChapter}>New Chapter</button>
          <button className="btn" onClick={copyLink}>{copied ? "Copied" : "Copy link"}</button>
          <button className="btn" onClick={() => window.print()}>Print / Save as PDF</button>
        </div>
      </div>
      <SkillGrid skills={skills} char={char} />
      <h2 className="section-title">Stamina and Willpower</h2>
      <div className="suit-grid">
        {TRACKS.map(([k, name]) => <Track key={k} name={name} value={char[k]} onChange={v => update({ [k]: v })} />)}
      </div>
      <h2 className="section-title">Aspects</h2>
      {char.aspects.length > 0 && <p className="hint">Each Aspect can give you up to its Level in Agency per Scene. After that, you can still Call it for fun.</p>}
      {!char.aspects.length && <div className="empty">No Aspects yet.</div>}
      <div className="stack">
        {char.aspects.map(x => {
          const a = aspects.find(q => q.id === x.id) || missing(x);
          // A Windfall pays its whole limit at once, so it gets one pip.
          const uses = a.type === "Windfall" ? 1 : a.type ? x.level : 0;
          const left = Math.round((1 - Math.min(x.used, uses) / uses) * x.level);
          return (
            <AspectCard key={x.uid} a={a} brief right={<span className="badge">Lv {x.level}</span>}>
              {x.note && <p className="fluff"><em>{x.note}</em></p>}
              {uses > 0 && (
                <div className="pips">
                  {/* Click one to mark it used, and click a used one to take it back. */}
                  {Array.from({ length: uses }, (_, i) => (
                    <button key={i} className={`pip${i < x.used ? " used" : ""}`}
                      aria-label={`${a.name} use ${i + 1}, ${i < x.used ? "used" : "ready"}`}
                      onClick={() => patch("aspects", x.uid, { used: i < x.used ? i : i + 1 })} />
                  ))}
                  <span className="no-print">{left} of {x.level} Agency left this Scene</span>
                </div>
              )}
            </AspectCard>
          );
        })}
      </div>
      {char.knacks.length > 0 && <h2 className="section-title">Knacks</h2>}
      <div className="stack">
        {char.knacks.map(x => (
          <EntryCard key={x.uid} e={find(knacks, x)}>{x.note && <p className="fluff"><em>{x.note}</em></p>}</EntryCard>
        ))}
      </div>
      {char.items.length > 0 && <h2 className="section-title">Items</h2>}
      <div className="stack">
        {char.items.map(x => {
          const e = find(items, x);
          return (
            <EntryCard key={x.uid} e={e} right={<>
              <span className="badge">×{x.qty}</span>
              {e.tags.includes("Consumable") && (
                <button className="btn small no-print" disabled={!x.qty} aria-label={`Use ${e.name}`}
                  onClick={() => patch("items", x.uid, { qty: x.qty - 1 })}>Use</button>
              )}
            </>}>{x.note && <p className="fluff"><em>{x.note}</em></p>}</EntryCard>
          );
        })}
      </div>
      {char.notes && <div className="print-only"><h2 className="section-title">Notes</h2><p style={{ whiteSpace: "pre-wrap", fontSize: 11 }}>{char.notes}</p></div>}
    </div>
  );
}

function CharacterManager({ state, setState, onClose }) {
  useEffect(() => {
    const f = e => e.key === "Escape" && onClose();
    addEventListener("keydown", f);
    return () => removeEventListener("keydown", f);
  }, []);
  const addChar = c => { setState(s => ({ active: c.uid, list: [...s.list, c] })); onClose(); };
  const del = c => {
    if (!confirm(`Delete ${c.name || "Unnamed hero"}? This can't be undone.`)) return;
    setState(s => {
      const list = s.list.filter(x => x.uid !== c.uid);
      if (!list.length) list.push(blank());
      return { list, active: s.active === c.uid ? list[0].uid : s.active };
    });
  };
  return (
    <div className="modal" onClick={onClose}>
      <div role="dialog" aria-label="Manage Characters" onClick={e => e.stopPropagation()}>
        <div className="row spread" style={{ marginBottom: 12 }}>
          <span className="title">Manage Characters</span>
          <button className="x" aria-label="Close" onClick={onClose}>✕</button>
        </div>
        {state.list.map(c => (
          <div key={c.uid} className="row spread" style={{ padding: "8px 0", borderTop: "0.5px solid var(--line)" }}>
            <div style={{ flex: 1, minWidth: 140 }}>
              <div className="title" style={c.uid === state.active ? { color: "var(--gold)" } : null}>{c.name || "Unnamed hero"}</div>
              <div className="hint">{c.concept}</div>
            </div>
            <div className="row">
              {c.uid !== state.active && <button className="btn small" onClick={() => { setState(s => ({ ...s, active: c.uid })); onClose(); }}>Open</button>}
              <button className="btn small" onClick={() => addChar({ ...JSON.parse(JSON.stringify(c)), uid: uid(), name: `${c.name || "Unnamed hero"} (copy)` })}>Duplicate</button>
              <button className="btn small danger" onClick={() => del(c)}>Delete</button>
            </div>
          </div>
        ))}
        <button className="btn" style={{ marginTop: 12 }} onClick={() => addChar(blank())}>+ New character</button>
        <p className="hint" style={{ marginTop: 12 }}>
          Characters are saved in this browser. To move one to another device, use Copy link on the character sheet.
        </p>
      </div>
    </div>
  );
}

function App() {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [state, setState] = useState(initialState);
  const [managing, setManaging] = useState(false);
  const [copied, setCopied] = useState(false);
  const tabFromUrl = () => {
    const t = new URLSearchParams(location.search).get("tab");
    return TABS.some(([k]) => k === t) ? t : "sheet";
  };
  const [tab, setTab] = useState(tabFromUrl);

  useEffect(() => {
    Promise.all([loadAspects(), loadSkills(), loadEntries("rulebook/knacks.md"), loadEntries("rulebook/items.md")])
      .then(([aspects, skills, knacks, items]) => setData({ aspects, skills, knacks, items }))
      .catch(e => setError(e.message));
    const back = () => setTab(tabFromUrl());
    addEventListener("popstate", back);
    return () => removeEventListener("popstate", back);
  }, []);
  useEffect(() => { localStorage.setItem(KEY, JSON.stringify(state)); }, [state]);

  if (error) return <LoadError error={error} />;
  if (!data) return <div className="loading">Loading…</div>;

  const char = state.list.find(c => c.uid === state.active) || state.list[0];
  const edit = fn => setState(s => ({ ...s, list: s.list.map(c => (c.uid === char.uid ? { ...c, ...fn(c) } : c)) }));
  const update = change => edit(() => change);
  // kind is "aspects", "knacks" or "items".
  const patch = (kind, id, change) => edit(c => ({ [kind]: c[kind].map(x => (x.uid === id ? { ...x, ...change } : x)) }));
  const drop = (kind, id) => edit(c => ({ [kind]: c[kind].filter(x => x.uid !== id) }));
  const add = (kind, x) => edit(c => ({ [kind]: [...c[kind], { uid: uid(), note: "", ...x }] }));
  // Potions stack up. Tools don't, since each one's a different tool.
  const addItem = e => {
    const have = e.tags.includes("Consumable") && char.items.find(x => x.id === e.id);
    if (have) patch("items", have.uid, { qty: Math.min(99, have.qty + 1) });
    else add("items", { id: e.id, qty: 1 });
  };
  const rest = heal => edit(c => ({
    aspects: c.aspects.map(a => ({ ...a, used: 0 })),
    ...Object.fromEntries(TRACKS.map(([k]) => {
      const wounds = heal ? 0 : c[k].wounds;
      return [k, { now: trackMax(wounds), wounds }];
    })),
  }));
  const goTo = t => { history.pushState(null, "", `?tab=${t}`); setTab(t); scrollTo(0, 0); };
  const copyLink = async () => {
    const url = `${location.origin}${location.pathname}#c=${encode(char)}`;
    try { await navigator.clipboard.writeText(url); setCopied(true); setTimeout(() => setCopied(false), 1500); }
    catch { prompt("Copy this link:", url); }
  };
  const shared = { ...data, char, patch, drop };

  return (
    <div>
      <Header left={<button className="btn" onClick={() => setManaging(true)}>Manage Characters</button>}>
        {TABS.map(([k, label]) => (
          <button key={k} className={`btn${tab === k ? " active" : ""}`} onClick={() => goTo(k)}>{label}</button>
        ))}
      </Header>
      {managing && <CharacterManager state={state} setState={setState} onClose={() => setManaging(false)} />}
      {tab === "build" && <BuildTab {...shared} update={update} goTo={goTo} />}
      {tab === "aspects" && <AspectsTab {...shared} add={id => add("aspects", { id, level: 1, used: 0 })} />}
      {tab === "knacks" && <EntriesTab key="knacks" {...shared} kind="knacks" noun="Knack" add={e => add("knacks", { id: e.id })} />}
      {tab === "items" && <EntriesTab key="items" {...shared} kind="items" noun="Item" add={addItem} />}
      {tab === "sheet" && <SheetTab {...shared} update={update} copyLink={copyLink} copied={copied}
        newScene={() => rest(false)} newChapter={() => rest(true)} />}
      {tab === "notes" && (
        <div className="page">
          <div className="eyebrow">Notes</div>
          <textarea aria-label="Notes" rows={18} placeholder="Session notes, items, people who owe you money…"
            value={char.notes} onChange={e => update({ notes: e.target.value })} />
        </div>
      )}
      <Footer />
    </div>
  );
}

// Nothing saved and nowhere in particular to go means you're new here, so start with the rules.
if (!loadSaved() && !location.search && !location.hash) location.replace("rulebook.html");
else ReactDOM.createRoot(document.getElementById("root")).render(<App />);
