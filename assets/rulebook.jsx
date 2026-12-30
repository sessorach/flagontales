const { useState, useEffect } = React;
const { REPO, getText, Header, Footer, LoadError } = window.FT;

const slug = s => s.toLowerCase().replace(/<[^>]+>|&[^;]+;/g, "").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
const chapterId = file => file.replace(/^\d+-|\.md$/g, "");

// One chapter's Markdown to HTML. Links to a chapter or a section become jumps on this page, and links to
// anything else in the repo go to GitHub.
function renderChapter(file, md) {
  const id = chapterId(file);
  const toc = [], used = {};
  const renderer = new marked.Renderer();
  renderer.heading = function ({ tokens, depth }) {
    const html = this.parser.parseInline(tokens);
    let hid = depth === 1 ? id : `${id}--${slug(html)}`;
    used[hid] = (used[hid] || 0) + 1;
    if (used[hid] > 1) hid += `-${used[hid]}`;
    if (depth <= 2) toc.push({ id: hid, depth, title: html.replace(/<em>.*?<\/em>/g, "").trim() });
    return `<h${depth} id="${hid}">${html}</h${depth}>`;
  };
  renderer.link = function ({ href, tokens }) {
    const chapter = href.match(/^(\d+-[\w-]+\.md)(?:#(.+))?$/);
    let to = href;
    if (chapter) to = `#${chapterId(chapter[1])}${chapter[2] ? `--${chapter[2]}` : ""}`;
    else if (href.startsWith("#")) to = `#${id}--${href.slice(1)}`;
    else if (!/^(https?:|mailto:)/.test(href)) to = new URL(href, `${REPO}rulebook/`).href;
    return `<a href="${to}">${this.parser.parseInline(tokens)}</a>`;
  };
  const html = marked.parse(md, { renderer })
    .replace(/<table>/g, '<div class="table"><table>').replace(/<\/table>/g, "</table></div>");
  return { id, html, toc };
}

function App() {
  const [chapters, setChapters] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    (async () => {
      const files = [...(await getText("rulebook/README.md")).matchAll(/\]\((\d+-[\w-]+\.md)\)/g)].map(m => m[1]);
      if (!files.length) throw new Error("no chapters listed in rulebook/README.md");
      const texts = await Promise.all(files.map(f => getText(`rulebook/${f}`)));
      setChapters(files.map((f, i) => renderChapter(f, texts[i])));
    })().catch(e => setError(e.message));
  }, []);

  // The browser looks for the #section before the chapters exist, so jump again once they do.
  useEffect(() => {
    if (chapters && location.hash) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
  }, [chapters]);

  if (error) return <LoadError error={error} />;
  if (!chapters) return <div className="loading">Loading the rulebook…</div>;
  return (
    <div>
      <Header rulebook>
        <a className="btn" href="index.html?tab=build">Builder</a>
        <a className="btn" href="index.html?tab=aspects">Aspects</a>
        <a className="btn" href="index.html?tab=knacks">Knacks</a>
        <a className="btn" href="index.html?tab=items">Items</a>
        <a className="btn" href="index.html?tab=sheet">Character sheet</a>
        <a className="btn" href="index.html?tab=notes">Notes</a>
      </Header>
      <div className="page rulebook-layout">
        <nav className="rulebook-toc no-print">
          <div className="eyebrow">Contents</div>
          {chapters.flatMap(c => c.toc).map(t => (
            <a key={t.id} href={`#${t.id}`} className={t.depth === 2 ? "sub" : ""} dangerouslySetInnerHTML={{ __html: t.title }} />
          ))}
        </nav>
        <main className="md">
          {chapters.map(c => <section key={c.id} dangerouslySetInnerHTML={{ __html: c.html }} />)}
        </main>
      </div>
      <Footer />
    </div>
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(<App />);
