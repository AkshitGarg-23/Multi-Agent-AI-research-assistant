import streamlit as st
from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ResearchMind",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow:wght@300;400;500;600;700;900&family=Barlow+Condensed:wght@700;900&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, [class*="css"] { font-family: 'Barlow', sans-serif; }

.stApp { background: #0d0d0d; color: #e0ddd8; }

#MainMenu, footer, header { visibility: hidden; }
.block-container {
    padding: 0 !important;
    max-width: 100% !important;
}

/* ─── LAYOUT WRAPPER ─── */
.rm-page {
    display: grid;
    grid-template-columns: 1fr 420px;
    min-height: 100vh;
}

/* ─── LEFT PANEL ─── */
.rm-left {
    padding: 4rem 4rem 4rem 5rem;
    border-right: 1px solid #1e1e1e;
    display: flex;
    flex-direction: column;
}

.rm-eyebrow {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    letter-spacing: 0.3em;
    text-transform: uppercase;
    color: #ff6b1a;
    margin-bottom: 1.6rem;
}

.rm-title {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: clamp(3.5rem, 7vw, 6.5rem);
    font-weight: 900;
    line-height: 0.92;
    letter-spacing: -0.02em;
    color: #f5f2ed;
    margin: 0 0 2rem;
    text-transform: uppercase;
}
.rm-title span { color: #ff6b1a; }

.rm-desc {
    font-size: 1rem;
    font-weight: 300;
    color: #666;
    line-height: 1.7;
    max-width: 520px;
    margin-bottom: 3rem;
    border-left: 2px solid #1e1e1e;
    padding-left: 1.2rem;
}

/* ─── INPUT LABEL ─── */
.rm-input-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.25em;
    text-transform: uppercase;
    color: #ff6b1a;
    margin-bottom: 0.6rem;
}

/* ─── Streamlit input override ─── */
.stTextInput > div > div > input {
    background: #151515 !important;
    border: 1px solid #2a2a2a !important;
    border-radius: 4px !important;
    color: #e0ddd8 !important;
    font-family: 'Barlow', sans-serif !important;
    font-size: 1rem !important;
    font-weight: 400 !important;
    padding: 0.9rem 1.2rem !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}
.stTextInput > div > div > input:focus {
    border-color: #ff6b1a !important;
    box-shadow: 0 0 0 3px rgba(255,107,26,0.1) !important;
}
.stTextInput > div > div > input::placeholder { color: #333 !important; }
.stTextInput label { display: none !important; }

/* ─── Button ─── */
.stButton > button {
    background: #ff6b1a !important;
    color: #0d0d0d !important;
    border: none !important;
    border-radius: 4px !important;
    font-family: 'Barlow', sans-serif !important;
    font-size: 1rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.03em !important;
    padding: 0.85rem 2rem !important;
    width: 100% !important;
    margin-top: 0.75rem !important;
    cursor: pointer !important;
    transition: background 0.15s, transform 0.1s !important;
    text-transform: uppercase !important;
}
.stButton > button:hover {
    background: #ff8540 !important;
    transform: translateY(-1px) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* ─── RIGHT PANEL ─── */
.rm-right {
    background: #0a0a0a;
    padding: 4rem 2.5rem;
    border-left: 1px solid #1a1a1a;
}

.rm-panel-title {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.3em;
    text-transform: uppercase;
    color: #3a3a3a;
    margin-bottom: 2rem;
}

/* ─── STEP CARDS ─── */
.step-row {
    display: flex;
    align-items: flex-start;
    gap: 1rem;
    padding: 1.1rem 1.2rem;
    border-radius: 6px;
    margin-bottom: 0.5rem;
    border: 1px solid #1a1a1a;
    background: #0d0d0d;
    transition: all 0.25s ease;
    position: relative;
}
.step-row.active {
    border-color: #ff6b1a;
    background: #130e09;
}
.step-row.done {
    border-color: #1e4a30;
    background: #0a1009;
}
.step-row.idle { opacity: 0.35; }

.step-badge {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.62rem;
    font-weight: 500;
    min-width: 2rem;
    text-align: center;
    padding: 0.2rem 0.4rem;
    border-radius: 3px;
    margin-top: 0.1rem;
    letter-spacing: 0.05em;
}
.step-badge.idle-badge   { color: #333; background: #181818; }
.step-badge.active-badge { color: #ff6b1a; background: rgba(255,107,26,0.12); }
.step-badge.done-badge   { color: #3dba72; background: rgba(61,186,114,0.1); }

.step-body { flex: 1; }
.step-name {
    font-size: 0.95rem;
    font-weight: 600;
    color: #e0ddd8;
    margin-bottom: 0.15rem;
    letter-spacing: 0.01em;
}
.step-row.idle .step-name { color: #333; }
.step-sub {
    font-size: 0.78rem;
    color: #3a3a3a;
    font-weight: 300;
}
.step-row.active .step-sub { color: #6b6560; }
.step-row.done .step-sub   { color: #2e6b45; }

.step-status {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.6rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    align-self: center;
}
.step-row.idle   .step-status { color: #252525; }
.step-row.active .step-status { color: #ff6b1a; }
.step-row.done   .step-status { color: #3dba72; }

/* ─── OUTPUT SECTION ─── */
.out-block {
    background: #0d0d0d;
    border: 1px solid #1e1e1e;
    border-radius: 6px;
    padding: 1.2rem 1.4rem;
    margin-top: 1.5rem;
}
.out-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.6rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #ff6b1a;
    margin-bottom: 0.8rem;
    padding-bottom: 0.6rem;
    border-bottom: 1px solid #1a1a1a;
}
.out-text {
    font-size: 0.82rem;
    line-height: 1.7;
    color: #555;
    font-family: 'JetBrains Mono', monospace;
    white-space: pre-wrap;
    max-height: 200px;
    overflow-y: auto;
}
.out-text::-webkit-scrollbar { width: 3px; }
.out-text::-webkit-scrollbar-thumb { background: #222; border-radius: 2px; }

.report-block {
    background: #090f0b;
    border: 1px solid #1e4030;
    border-radius: 6px;
    padding: 1.6rem 1.8rem;
    margin-top: 1rem;
}
.report-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.6rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #3dba72;
    margin-bottom: 1rem;
    padding-bottom: 0.6rem;
    border-bottom: 1px solid #1a2e22;
}
.report-text {
    font-size: 0.9rem;
    line-height: 1.85;
    color: #b0ada6;
    font-family: 'Barlow', sans-serif;
    max-height: 360px;
    overflow-y: auto;
}
.report-text::-webkit-scrollbar { width: 3px; }
.report-text::-webkit-scrollbar-thumb { background: #1e3a28; border-radius: 2px; }

.critic-block {
    background: #0c0910;
    border: 1px solid #2a1e40;
    border-radius: 6px;
    padding: 1.4rem 1.6rem;
    margin-top: 1rem;
}
.critic-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.6rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #9b7fd4;
    margin-bottom: 0.8rem;
    padding-bottom: 0.6rem;
    border-bottom: 1px solid #1e1628;
}
.critic-text {
    font-size: 0.86rem;
    line-height: 1.75;
    color: #7a7080;
    font-family: 'Barlow', sans-serif;
    max-height: 240px;
    overflow-y: auto;
}

/* ─── DONE BADGE ─── */
.done-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    background: rgba(61,186,114,0.1);
    border: 1px solid rgba(61,186,114,0.2);
    color: #3dba72;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.62rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    padding: 0.3rem 0.8rem;
    border-radius: 20px;
    margin-top: 2rem;
}

/* ─── EXPANDER ─── */
details summary {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.7rem !important;
    color: #333 !important;
    letter-spacing: 0.1em !important;
    cursor: pointer;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# LAYOUT  (left input panel  |  right pipeline panel)
# ─────────────────────────────────────────────────────────────────────────────
left_col, right_col = st.columns([1.6, 1], gap="small")

# ══ LEFT ══════════════════════════════════════════════════════════════════════
with left_col:
    st.markdown("""
    <div style="padding: 4rem 3rem 2rem 4rem;">
        <div class="rm-eyebrow">Multi-Agent AI System</div>
        <h1 class="rm-title">Research<span>Mind</span></h1>
        <p class="rm-desc">
            Four specialized AI agents collaborate — searching, scraping,
            writing, and critiquing — to deliver a polished research report
            on any topic.
        </p>
        <div class="rm-input-label">Research Topic</div>
    </div>
    """, unsafe_allow_html=True)

    with st.container():
        st.markdown('<div style="padding: 0 3rem 0 4rem;">', unsafe_allow_html=True)
        topic = st.text_input(
            label="topic",
            placeholder="e.g. Quantum computing breakthroughs in 2025",
            label_visibility="collapsed",
            key="topic_input",
        )
        run = st.button("⚡ Run Research Pipeline")
        st.markdown('</div>', unsafe_allow_html=True)

# ══ RIGHT ═════════════════════════════════════════════════════════════════════
STEPS = [
    ("01", "Search Agent",  "Gathers recent web information"),
    ("02", "Reader Agent",  "Scrapes top resource for depth"),
    ("03", "Writer Chain",  "Drafts the structured report"),
    ("04", "Critic Chain",  "Reviews quality & scores report"),
]

def render_pipeline(active: int, done: list, right_placeholder):
    html = '<div style="padding: 3.5rem 2.5rem 2rem;">'
    html += '<div class="rm-panel-title">Pipeline</div>'
    for i, (num, name, desc) in enumerate(STEPS):
        idx = i + 1
        if idx in done:
            row_cls   = "done"
            badge_cls = "done-badge"
            icon      = "✓"
            status    = "DONE"
        elif idx == active:
            row_cls   = "active"
            badge_cls = "active-badge"
            icon      = "◉"
            status    = "RUNNING"
        else:
            row_cls   = "idle"
            badge_cls = "idle-badge"
            icon      = num
            status    = "WAITING"
        html += f"""
        <div class="step-row {row_cls}">
            <div class="step-badge {badge_cls}">{icon}</div>
            <div class="step-body">
                <div class="step-name">{name}</div>
                <div class="step-sub">{desc}</div>
            </div>
            <div class="step-status">{status}</div>
        </div>"""
    html += '</div>'
    right_placeholder.markdown(html, unsafe_allow_html=True)

with right_col:
    pipeline_ph = st.empty()

# Initial idle state
render_pipeline(active=0, done=[], right_placeholder=pipeline_ph)

# ══ RUN ═══════════════════════════════════════════════════════════════════════
if run and topic.strip():
    state = {}

    # Output area sits below both columns
    out_ph = st.empty()

    # ── Step 1 ──────────────────────────────────────────────────────────────
    render_pipeline(active=1, done=[], right_placeholder=pipeline_ph)
    with out_ph.container():
        with st.spinner("Search agent scanning the web…"):
            search_agent = build_search_agent()
            res = search_agent.invoke({
                "messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]
            })
            state["search_results"] = res["messages"][-1].content

    # ── Step 2 ──────────────────────────────────────────────────────────────
    render_pipeline(active=2, done=[1], right_placeholder=pipeline_ph)
    with out_ph.container():
        st.markdown(f"""
        <div class="out-block">
            <div class="out-label">Search Results</div>
            <div class="out-text">{state['search_results'][:1000]}{'…' if len(state['search_results'])>1000 else ''}</div>
        </div>
        """, unsafe_allow_html=True)
        with st.spinner("Reader agent scraping top resource…"):
            reader_agent = build_reader_agent()
            rr = reader_agent.invoke({
                "messages": [("user",
                    f"Based on the following search results about '{topic}', "
                    f"pick the most relevant URL and scrape it for deeper content.\n\n"
                    f"Search Results:\n{state['search_results'][:800]}"
                )]
            })
            state["scraped_content"] = rr["messages"][-1].content

    # ── Step 3 ──────────────────────────────────────────────────────────────
    render_pipeline(active=3, done=[1, 2], right_placeholder=pipeline_ph)
    with out_ph.container():
        st.markdown(f"""
        <div class="out-block">
            <div class="out-label">Search Results</div>
            <div class="out-text">{state['search_results'][:700]}…</div>
        </div>
        <div class="out-block">
            <div class="out-label">Scraped Content</div>
            <div class="out-text">{state['scraped_content'][:900]}{'…' if len(state['scraped_content'])>900 else ''}</div>
        </div>
        """, unsafe_allow_html=True)
        with st.spinner("Writer drafting the report…"):
            research_combined = (
                f"SEARCH RESULTS:\n{state['search_results']}\n\n"
                f"DETAILED SCRAPED CONTENT:\n{state['scraped_content']}"
            )
            state["report"] = writer_chain.invoke({
                "topic": topic,
                "research": research_combined,
            })

    # ── Step 4 ──────────────────────────────────────────────────────────────
    render_pipeline(active=4, done=[1, 2, 3], right_placeholder=pipeline_ph)
    with out_ph.container():
        st.markdown(f"""
        <div class="out-block">
            <div class="out-label">Search Results</div>
            <div class="out-text">{state['search_results'][:500]}…</div>
        </div>
        <div class="out-block">
            <div class="out-label">Scraped Content</div>
            <div class="out-text">{state['scraped_content'][:500]}…</div>
        </div>
        <div class="report-block">
            <div class="report-label">Draft Report</div>
            <div class="report-text">{state['report']}</div>
        </div>
        """, unsafe_allow_html=True)
        with st.spinner("Critic reviewing the report…"):
            state["feedback"] = critic_chain.invoke({"report": state["report"]})

    # ── All done ────────────────────────────────────────────────────────────
    render_pipeline(active=0, done=[1, 2, 3, 4], right_placeholder=pipeline_ph)

    # Final results
    out_ph.empty()
    with st.container():
        st.markdown(f"""
        <div style="padding: 0 4rem 0 4rem;">
            <div class="report-block">
                <div class="report-label">📄 Final Report — {topic}</div>
                <div class="report-text">{state['report']}</div>
            </div>
            <div class="critic-block">
                <div class="critic-label">🔎 Critic Feedback</div>
                <div class="critic-text">{state['feedback']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Done pill in right column
        with right_col:
            st.markdown("""
            <div style="padding: 0 2.5rem;">
                <div class="done-pill">✓ &nbsp;Pipeline Complete</div>
            </div>
            """, unsafe_allow_html=True)

        # Raw data expanders
        with st.expander("▸ Raw search results"):
            st.text(state["search_results"])
        with st.expander("▸ Raw scraped content"):
            st.text(state["scraped_content"])

elif run and not topic.strip():
    st.warning("Please enter a research topic before running the pipeline.")