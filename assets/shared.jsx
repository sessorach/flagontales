// Shared by index.html and rulebook.html. Everything goes on window.FT, since these are plain scripts.
//
// The site has no data of its own. It reads the files in rulebook/ when it loads, so a rules edit
// shows up as soon as it's pushed. What it depends on:
//   rulebook/README.md    the chapter list: links that look like (01-some-name.md), in order
//   rulebook/03-skills.md "## Suit: Group", then "### Skill", then text, then "*Example uses: ...*"
//   rulebook/aspects.csv  the columns named in loadAspects below
// If one of those changes shape, the page says what's wrong and doesn't show an empty list.
window.FT = (() => {
  const REPO = "https://github.com/sessorach/flagontales/blob/main/";
  const SUIT_GLYPH = { Hearts: "♥", Clubs: "♣", Diamonds: "◆", Spades: "♠" };

  async function getText(path) {
    const r = await fetch(path, { cache: "no-cache" });
    if (!r.ok) throw new Error(`${path} returned ${r.status}`);
    return r.text();
  }

  function parseCSV(text) {
    const rows = [[]];
    let cell = "", quoted = false;
    for (let i = 0; i < text.length; i++) {
      const c = text[i];
      if (quoted) {
        if (c === '"' && text[i + 1] === '"') { cell += '"'; i++; }
        else if (c === '"') quoted = false;
        else cell += c;
      } else if (c === '"') quoted = true;
      else if (c === ",") { rows[rows.length - 1].push(cell); cell = ""; }
      else if (c === "\n") { rows[rows.length - 1].push(cell); cell = ""; rows.push([]); }
      else if (c !== "\r") cell += c;
    }
    if (cell || rows[rows.length - 1].length) rows[rows.length - 1].push(cell);
    const [head, ...body] = rows.filter(r => r.length > 1);
    return body.map(r => Object.fromEntries(head.map((h, i) => [h, r[i] ?? ""])));
  }

  async function loadAspects() {
    const rows = parseCSV(await getText("rulebook/aspects.csv"));
    const need = ["ID", "Name", "Role", "Works When", "Call This When", "Payoff", "Details", "Counts", "Doesn't Count", "Payout Type"];
    const missing = need.filter(k => !rows.length || !(k in rows[0]));
    if (missing.length) throw new Error(`rulebook/aspects.csv is missing: ${missing.join(", ")}`);
    return rows.map(r => ({
      id: r.ID, name: r.Name, role: r.Role, when: r["Works When"], call: r["Call This When"],
      payoff: r.Payoff, details: r.Details, counts: r.Counts, not: r["Doesn't Count"], type: r["Payout Type"],
    }));
  }

  async function loadSkills() {
    const skills = [];
    let suit = null, group = null;
    for (const block of (await getText("rulebook/03-skills.md")).split(/\n(?=#{2,3} )/)) {
      const [head, ...rest] = block.split("\n");
      const s = head.match(/^## (Clubs|Hearts|Diamonds|Spades): (.+)$/);
      if (s) { [, suit, group] = s; continue; }
      if (head.startsWith("## ")) { suit = null; continue; }
      if (!suit || !head.startsWith("### ")) continue;
      const body = rest.join("\n").trim();
      const uses = body.match(/\*Example uses: (.+?)\*/);
      skills.push({
        name: head.slice(4).trim(), suit, group, uses: uses ? uses[1] : "",
        text: body.replace(/\*Example uses: .+?\*/, "").trim(),
      });
    }
    if (!skills.length) throw new Error("no Skills found in rulebook/03-skills.md");
    return skills;
  }

  const Suit = ({ suit }) => (
    <span className={/Hearts|Diamonds/.test(suit) ? "suit-red" : "suit-black"} title={suit}>{SUIT_GLYPH[suit]}</span>
  );

  // The Aspect text only uses *italics* and paragraphs.
  const Prose = ({ text, className }) => text.split(/\n\n+/).filter(Boolean).map((p, i) => (
    <p key={i} className={className}>
      {p.split(/\*([^*]+)\*/).map((t, j) => (j % 2 ? <em key={j}>{t}</em> : t))}
    </p>
  ));

  function Header({ left, children, rulebook }) {
    return (
      <header className="site-header no-print">
        <a className="brand" href="index.html">
          <b>Flagon Tales</b><span>A narrative tabletop RPG</span>
        </a>
        {left && <div className="site-header-left">{left}</div>}
        <nav className="site-header-nav">
          {children}
          <span className="divider" aria-hidden="true" />
          <a className={`btn book${rulebook ? " active" : ""}`} href="rulebook.html">Rulebook</a>
        </nav>
      </header>
    );
  }

  const Footer = () => (
    <footer className="no-print">
      Flagon Tales is a project by Friendly Flagon Games. The rules are still being written, so expect them to change.
    </footer>
  );

  const LoadError = ({ error }) => (
    <div className="load-error"><strong>Couldn't load the rules</strong><p>Error: {error}</p></div>
  );

  return { REPO, getText, loadAspects, loadSkills, Suit, Prose, Header, Footer, LoadError };
})();
