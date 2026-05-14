"use client";

import { useState, useEffect, useRef } from "react";
import { motion, useInView } from "framer-motion";
import { Terminal, Cpu, Mic, Zap, ArrowRight, Check, Code, Shield, Search, FileCode, ChevronRight } from "lucide-react";

/* ────────────────────────────────────────────────────────────
   Animated Section Wrapper
   ──────────────────────────────────────────────────────────── */
function FadeInSection({ children, delay = 0 }: { children: React.ReactNode; delay?: number }) {
  const ref = useRef(null);
  const isInView = useInView(ref, { once: true, margin: "-80px" });
  return (
    <motion.div
      ref={ref}
      initial={{ opacity: 0, y: 30 }}
      animate={isInView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.6, delay }}
    >
      {children}
    </motion.div>
  );
}

/* ────────────────────────────────────────────────────────────
   Terminal Component
   ──────────────────────────────────────────────────────────── */
function FloatingTerminal({ title, lines, delay = 0 }: { title: string; lines: { text: string; color?: string }[]; delay?: number }) {
  const [visibleLines, setVisibleLines] = useState(0);
  const ref = useRef(null);
  const isInView = useInView(ref, { once: true });

  useEffect(() => {
    if (!isInView) return;
    const timer = setTimeout(() => {
      const interval = setInterval(() => {
        setVisibleLines((prev) => {
          if (prev >= lines.length) { clearInterval(interval); return prev; }
          return prev + 1;
        });
      }, 400);
      return () => clearInterval(interval);
    }, delay);
    return () => clearTimeout(timer);
  }, [isInView, lines.length, delay]);

  return (
    <motion.div
      ref={ref}
      className="terminal-window glass-panel"
      initial={{ opacity: 0, y: 20 }}
      animate={isInView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.8, delay: delay / 1000 }}
      style={{ background: "var(--terminal-bg)", width: "100%" }}
    >
      <div className="terminal-header">
        <div className="terminal-dot dot-red" />
        <div className="terminal-dot dot-yellow" />
        <div className="terminal-dot dot-green" />
        <span style={{ marginLeft: "12px", color: "var(--text-secondary)", fontSize: "0.8rem" }}>{title}</span>
      </div>
      <div style={{ padding: "20px", minHeight: "160px", fontSize: "0.85rem", lineHeight: 1.7 }}>
        {lines.slice(0, visibleLines).map((line, i) => (
          <div key={i} style={{ color: line.color || "var(--text-secondary)" }}>{line.text}</div>
        ))}
        {visibleLines < lines.length && <span style={{ animation: "blink 1s step-end infinite", color: "var(--accent)" }}>▌</span>}
      </div>
    </motion.div>
  );
}

/* ────────────────────────────────────────────────────────────
   Main Page
   ──────────────────────────────────────────────────────────── */
export default function Home() {
  const [heroTyped, setHeroTyped] = useState("");
  const fullCmd = '$ bhai-code text "optimize this Dockerfile"';

  useEffect(() => {
    let i = 0;
    const id = setInterval(() => {
      if (i < fullCmd.length) { setHeroTyped(fullCmd.slice(0, i + 1)); i++; }
      else clearInterval(id);
    }, 70);
    return () => clearInterval(id);
  }, []);

  return (
    <main style={{ minHeight: "100vh", position: "relative" }}>
      <div className="bg-gradient-radial" />

      {/* ─── NAV ─── */}
      <nav style={{ padding: "20px 0", borderBottom: "1px solid var(--border)", position: "sticky", top: 0, zIndex: 50, background: "rgba(5,5,5,0.85)", backdropFilter: "blur(12px)" }}>
        <div className="container" style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <a href="#" style={{ fontWeight: 700, fontSize: "1.4rem", display: "flex", alignItems: "center", gap: "8px", textDecoration: "none", color: "var(--text-primary)" }}>
            <span className="gradient-text">BHAI</span>-CLI
          </a>
          <div style={{ display: "flex", gap: "28px", alignItems: "center" }}>
            <a href="#features" style={{ color: "var(--text-secondary)", textDecoration: "none", fontSize: "0.9rem", transition: "color 0.2s" }}>Features</a>
            <a href="#how-it-works" style={{ color: "var(--text-secondary)", textDecoration: "none", fontSize: "0.9rem" }}>How It Works</a>
            <a href="#docs" style={{ color: "var(--text-secondary)", textDecoration: "none", fontSize: "0.9rem" }}>Docs</a>
            <a href="https://github.com/madhavkapila/bhai-cli" target="_blank" rel="noopener noreferrer"
              style={{ color: "var(--text-primary)", display: "flex", alignItems: "center", gap: "6px", padding: "8px 16px", borderRadius: "8px", border: "1px solid var(--border)", fontSize: "0.85rem", textDecoration: "none" }}>
              <Code size={16} /> GitHub
            </a>
          </div>
        </div>
      </nav>

      {/* ─── HERO ─── */}
      <section style={{ padding: "120px 0 80px", textAlign: "center" }}>
        <div className="container">
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.8 }}>
            <div style={{ display: "inline-block", padding: "6px 18px", borderRadius: "99px", border: "1px solid var(--border)", background: "rgba(255,255,255,0.04)", marginBottom: "28px", fontSize: "0.85rem" }}>
              <span style={{ color: "var(--accent)" }}>v0.1.0</span> · 22 Indian Languages · Dual-Brain · Universal LLM
            </div>

            <h1 style={{ fontSize: "clamp(2.5rem, 6vw, 4.5rem)", fontWeight: 700, margin: "0 0 24px", lineHeight: 1.1 }}>
              Your 10x Senior SDE<br />
              <span className="gradient-text glow-text">from India. 🇮🇳</span>
            </h1>

            <p style={{ fontSize: "1.15rem", color: "var(--text-secondary)", maxWidth: "620px", margin: "0 auto 48px", lineHeight: 1.7 }}>
              Code in any of 22 Indian languages. A Dual-Brain CLI with Indic-native voice, universal LLM support, and MCP-style tool orchestration.
            </p>

            <div style={{ display: "flex", gap: "16px", justifyContent: "center", flexWrap: "wrap" }}>
              <a href="#docs" style={{
                background: "var(--text-primary)", color: "var(--bg-primary)", padding: "14px 28px",
                borderRadius: "10px", fontWeight: 600, border: "none", cursor: "pointer",
                display: "inline-flex", alignItems: "center", gap: "8px", fontSize: "1rem", textDecoration: "none"
              }}>
                Get Started <ArrowRight size={18} />
              </a>
              <div className="glass-panel" style={{
                color: "var(--text-primary)", padding: "14px 28px", borderRadius: "10px",
                fontWeight: 500, display: "inline-flex", alignItems: "center", gap: "10px", fontSize: "0.95rem",
                fontFamily: "var(--font-fira-code), monospace", cursor: "pointer", userSelect: "all"
              }}>
                <Terminal size={16} style={{ color: "var(--accent)" }} /> pip install bhai-cli
              </div>
            </div>
          </motion.div>

          {/* Hero Terminal */}
          <motion.div initial={{ opacity: 0, y: 40 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 1, delay: 0.3 }}
            className="terminal-window glass-panel"
            style={{ maxWidth: "780px", margin: "72px auto 0", textAlign: "left", background: "var(--terminal-bg)" }}>
            <div className="terminal-header">
              <div className="terminal-dot dot-red" /><div className="terminal-dot dot-yellow" /><div className="terminal-dot dot-green" />
              <span style={{ marginLeft: "12px", color: "var(--text-secondary)", fontSize: "0.8rem" }}>bash — bhai-cli</span>
            </div>
            <div style={{ padding: "24px", minHeight: "250px", fontSize: "0.88rem", lineHeight: 1.7 }}>
              <div style={{ marginBottom: "12px" }}>
                <span style={{ color: "#22c55e" }}>➜</span> <span style={{ color: "var(--accent)" }}>~</span> {heroTyped}<span style={{ animation: "blink 1s step-end infinite" }}>_</span>
              </div>
              {heroTyped.length >= fullCmd.length && (
                <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.5 }}>
                  <div style={{ color: "var(--text-secondary)", marginBottom: "12px" }}>
                    <span style={{ color: "#818cf8" }}>[VibeLLM]</span> Parsing intent via sarvam/sarvam-105b...<br />
                    <span style={{ color: "#818cf8" }}>[VibeLLM]</span> Task extracted → CoderAgent<br />
                    <span style={{ color: "#eab308" }}>[Tool]</span> execute_bash: &quot;docker build -t app .&quot;
                  </div>
                  <div style={{ background: "rgba(56,189,248,0.08)", padding: "14px 16px", borderRadius: "8px", borderLeft: "3px solid var(--accent)" }}>
                    <span style={{ color: "var(--accent)", fontWeight: 600 }}>🎤 BHAI:</span>{" "}
                    <span style={{ color: "#e2e8f0" }}>&quot;Boss, entrypoint optimize kar diya. Base image Alpine lagayi. Ab build time 40% fast hai. Chalega?&quot;</span>
                  </div>
                </motion.div>
              )}
            </div>
          </motion.div>
        </div>
      </section>

      {/* ─── FEATURES ─── */}
      <section id="features" style={{ padding: "100px 0", borderTop: "1px solid var(--border)" }}>
        <div className="container">
          <FadeInSection>
            <h2 style={{ fontSize: "2.5rem", textAlign: "center", marginBottom: "16px" }}>
              Engineered for <span className="gradient-text">Performance</span>
            </h2>
            <p style={{ textAlign: "center", color: "var(--text-secondary)", maxWidth: "600px", margin: "0 auto 64px" }}>
              Every decision — from architecture to dependencies — is made with a religious devotion to speed and simplicity.
            </p>
          </FadeInSection>

          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))", gap: "24px" }}>
            {[
              { icon: <Cpu size={24} />, title: "Dual-Brain Architecture", desc: "VibeLLM handles persona & intent. CoderAgent handles tool execution. Two brains, one CLI — clean separation of concerns." },
              { icon: <Mic size={24} />, title: "22 Indian Languages", desc: "Speak in Hindi, Punjabi, Bengali, Tamil, Telugu, Gujarati, Marathi, Kannada, Malayalam — all 22 official Indian languages via Sarvam AI." },
              { icon: <Zap size={24} />, title: "Universal LLM Support", desc: "OpenAI, Anthropic, Groq, Gemini, Mistral, Cerebras, Ollama, Sarvam — every provider on Earth, via litellm." },
              { icon: <Shield size={24} />, title: "Hard Guardrails", desc: "Every bash command requires explicit [Y/n] confirmation. BHAI never executes without 'Haan' from the user." },
              { icon: <Search size={24} />, title: "Real-Time Web Search", desc: "Built-in DuckDuckGo search for debugging errors, looking up docs, and finding solutions — no API key needed." },
              { icon: <FileCode size={24} />, title: "Smart Codebase Scanner", desc: "AST-powered signature extraction prevents context-rot. Tree + signatures by default, full content only when requested." },
            ].map((feature, i) => (
              <FadeInSection key={i} delay={i * 0.1}>
                <motion.div whileHover={{ y: -4, borderColor: "var(--accent)" }}
                  className="glass-panel" style={{ padding: "32px", borderRadius: "16px", height: "100%", transition: "border-color 0.3s" }}>
                  <div style={{ background: "rgba(56,189,248,0.1)", width: "48px", height: "48px", borderRadius: "12px", display: "flex", alignItems: "center", justifyContent: "center", color: "var(--accent)", marginBottom: "20px" }}>
                    {feature.icon}
                  </div>
                  <h3 style={{ fontSize: "1.15rem", margin: "0 0 12px", fontWeight: 600 }}>{feature.title}</h3>
                  <p style={{ color: "var(--text-secondary)", margin: 0, lineHeight: 1.6, fontSize: "0.95rem" }}>{feature.desc}</p>
                </motion.div>
              </FadeInSection>
            ))}
          </div>
        </div>
      </section>

      {/* ─── HOW IT WORKS ─── */}
      <section id="how-it-works" style={{ padding: "100px 0", borderTop: "1px solid var(--border)" }}>
        <div className="container">
          <FadeInSection>
            <h2 style={{ fontSize: "2.5rem", textAlign: "center", marginBottom: "16px" }}>
              How It <span className="gradient-text">Works</span>
            </h2>
            <p style={{ textAlign: "center", color: "var(--text-secondary)", maxWidth: "600px", margin: "0 auto 64px" }}>
              Three steps. One command. Infinite swagger.
            </p>
          </FadeInSection>

          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(350px, 1fr))", gap: "32px" }}>
            <FadeInSection delay={0}>
              <FloatingTerminal title="Step 1 — Install" lines={[
                { text: "$ pip install bhai-cli", color: "#22c55e" },
                { text: "Collecting bhai-cli..." },
                { text: "Installing litellm, typer, rich, pyfiglet..." },
                { text: "Successfully installed bhai-cli-0.1.0", color: "#22c55e" },
              ]} delay={200} />
            </FadeInSection>

            <FadeInSection delay={0.2}>
              <FloatingTerminal title="Step 2 — Configure" lines={[
                { text: "$ bhai-code setup", color: "#22c55e" },
                { text: "━━━ Brain A: VibeLLM ━━━", color: "var(--accent)" },
                { text: "VibeLLM model: sarvam/sarvam-105b" },
                { text: "━━━ Brain B: CoderAgent ━━━", color: "var(--accent)" },
                { text: "CoderAgent model: groq/llama-3.3-70b" },
                { text: "✅ Config saved!", color: "#22c55e" },
              ]} delay={600} />
            </FadeInSection>
          </div>

          <div style={{ maxWidth: "750px", margin: "32px auto 0" }}>
            <FadeInSection delay={0.4}>
              <FloatingTerminal title="Step 3 — Build" lines={[
                { text: '$ bhai-code text "find all TODO comments and fix them" --interactive', color: "#22c55e" },
                { text: "[VibeLLM] Intent parsed → codebase scan + fix TODOs", color: "#818cf8" },
                { text: "[Tool] codebase_context: scanning ./src/", color: "#eab308" },
                { text: "[Tool] execute_bash: grep -rn 'TODO' ./src/", color: "#eab308" },
                { text: "Found 3 TODOs across 2 files.", color: "var(--text-secondary)" },
                { text: '🎤 BHAI: "Boss, 3 TODOs mile. 2 toh trivial hain, 1 mein logic change chahiye. Fix karun?"', color: "#e2e8f0" },
              ]} delay={1000} />
            </FadeInSection>
          </div>
        </div>
      </section>

      {/* ─── DOCS / QUICK START ─── */}
      <section id="docs" style={{ padding: "100px 0", borderTop: "1px solid var(--border)" }}>
        <div className="container">
          <FadeInSection>
            <h2 style={{ fontSize: "2.5rem", textAlign: "center", marginBottom: "16px" }}>
              Quick <span className="gradient-text">Start</span>
            </h2>
            <p style={{ textAlign: "center", color: "var(--text-secondary)", maxWidth: "600px", margin: "0 auto 64px" }}>
              Everything you need to get BHAI running in under a minute.
            </p>
          </FadeInSection>

          <div style={{ maxWidth: "800px", margin: "0 auto" }}>
            {[
              { title: "Installation", code: "pip install bhai-cli\n\n# With voice support (optional):\npip install \"bhai-cli[audio]\"\nsudo apt install libportaudio2  # Linux only" },
              { title: "Setup Your Brains", code: "bhai-code setup\n\n# Configure:\n#   Brain A (VibeLLM):    sarvam/sarvam-105b\n#   Brain B (CoderAgent): groq/llama-3.3-70b-versatile\n#   Sarvam AI key:        (optional, for voice)" },
              { title: "Text Mode", code: "# Single prompt\nbhai-code text \"find all TODO comments in this project\"\n\n# Interactive chat\nbhai-code text \"what does this codebase do?\" --interactive\n\n# Override models on the fly\nbhai-code text \"optimize this\" --vibe-model openai/gpt-4o --coder-model anthropic/claude-sonnet-4-20250514" },
              { title: "Voice Mode", code: "# Live microphone\nbhai-code listen\n\n# From audio file\nbhai-code listen --file recording.wav" },
            ].map((section, i) => (
              <FadeInSection key={i} delay={i * 0.1}>
                <div style={{ marginBottom: "32px" }}>
                  <h3 style={{ fontSize: "1.2rem", marginBottom: "12px", display: "flex", alignItems: "center", gap: "8px" }}>
                    <ChevronRight size={18} style={{ color: "var(--accent)" }} /> {section.title}
                  </h3>
                  <pre style={{
                    background: "var(--terminal-bg)", padding: "20px", borderRadius: "12px",
                    border: "1px solid var(--border)", overflow: "auto", fontSize: "0.85rem",
                    fontFamily: "var(--font-fira-code), monospace", lineHeight: 1.7, color: "#e2e8f0"
                  }}>
                    <code>{section.code}</code>
                  </pre>
                </div>
              </FadeInSection>
            ))}
          </div>

          {/* Model Support Table */}
          <FadeInSection delay={0.3}>
            <div style={{ maxWidth: "800px", margin: "48px auto 0" }}>
              <h3 style={{ fontSize: "1.3rem", marginBottom: "20px", textAlign: "center" }}>Supported Providers</h3>
              <div className="glass-panel" style={{ borderRadius: "12px", overflow: "hidden" }}>
                <table style={{ width: "100%", borderCollapse: "collapse" }}>
                  <thead>
                    <tr style={{ borderBottom: "1px solid var(--border)" }}>
                      <th style={{ padding: "14px 20px", textAlign: "left", color: "var(--accent)", fontSize: "0.85rem", fontWeight: 600 }}>Provider</th>
                      <th style={{ padding: "14px 20px", textAlign: "left", color: "var(--accent)", fontSize: "0.85rem", fontWeight: 600 }}>Format</th>
                      <th style={{ padding: "14px 20px", textAlign: "left", color: "var(--accent)", fontSize: "0.85rem", fontWeight: 600 }}>Example</th>
                    </tr>
                  </thead>
                  <tbody>
                    {[
                      ["OpenAI", "openai/model", "openai/gpt-4o"],
                      ["Anthropic", "anthropic/model", "anthropic/claude-sonnet-4-20250514"],
                      ["Google Gemini", "gemini/model", "gemini/gemini-2.5-flash"],
                      ["Groq", "groq/model", "groq/llama-3.3-70b-versatile"],
                      ["Sarvam AI", "sarvam/model", "sarvam/sarvam-105b"],
                      ["Mistral", "mistral/model", "mistral/mistral-large-latest"],
                      ["Cerebras", "cerebras/model", "cerebras/llama-3.3-70b"],
                      ["Ollama", "ollama/model", "ollama/llama3"],
                    ].map(([provider, format, example], i) => (
                      <tr key={i} style={{ borderBottom: "1px solid var(--border)" }}>
                        <td style={{ padding: "12px 20px", color: "var(--text-primary)", fontSize: "0.9rem", fontWeight: 500 }}>{provider}</td>
                        <td style={{ padding: "12px 20px", fontFamily: "var(--font-fira-code), monospace", fontSize: "0.8rem", color: "var(--text-secondary)" }}>{format}</td>
                        <td style={{ padding: "12px 20px", fontFamily: "var(--font-fira-code), monospace", fontSize: "0.8rem", color: "#818cf8" }}>{example}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </FadeInSection>
        </div>
      </section>

      {/* ─── LANGUAGES SHOWCASE (Apple-style) ─── */}
      <section style={{ padding: "120px 0", borderTop: "1px solid var(--border)", textAlign: "center", overflow: "hidden" }}>
        <div className="container">
          <FadeInSection>
            <p style={{ color: "var(--text-secondary)", fontSize: "0.9rem", marginBottom: "24px", letterSpacing: "2px", textTransform: "uppercase" }}>Code in your language</p>
            <h2 style={{ fontSize: "clamp(1.8rem, 4vw, 2.8rem)", marginBottom: "64px", lineHeight: 1.3 }}>
              <span className="gradient-text">&quot;Bhai, Dockerize kar de&quot;</span>
            </h2>
          </FadeInSection>
          <div style={{ display: "flex", flexDirection: "column", gap: "28px", alignItems: "center" }}>
            {[
              { lang: "Hindi", text: "\u092d\u093e\u0908, Dockerize \u0915\u0930 \u0926\u0947", script: "\u0926\u0947\u0935\u0928\u093e\u0917\u0930\u0940" },
              { lang: "Punjabi", text: "\u0a2d\u0a3e\u0a08, Dockerize \u0a15\u0a30 \u0a26\u0a47", script: "\u0a17\u0a41\u0a30\u0a2e\u0a41\u0a16\u0a40" },
              { lang: "Bengali", text: "\u09ad\u09be\u0987, Dockerize \u0995\u09b0\u09c7 \u09a6\u09be\u0993", script: "\u09ac\u09be\u0982\u09b2\u09be" },
              { lang: "Tamil", text: "\u0ba4\u0bae\u0bcd\u0baa\u0bbf, Dockerize \u0b9a\u0bc6\u0baf\u0bcd", script: "\u0ba4\u0bae\u0bbf\u0bb4\u0bcd" },
              { lang: "Telugu", text: "\u0c05\u0c28\u0c4d\u0c28\u0c3e, Dockerize \u0c1a\u0c47\u0c2f\u0c3f", script: "\u0c24\u0c46\u0c32\u0c41\u0c17\u0c41" },
              { lang: "Gujarati", text: "\u0aad\u0abe\u0a88, Dockerize \u0a95\u0ab0\u0acb", script: "\u0a97\u0ac1\u0a9c\u0ab0\u0abe\u0aa4\u0ac0" },
              { lang: "Kannada", text: "\u0c85\u0ca3\u0ccd\u0ca3\u0cbe, Dockerize \u0cae\u0cbe\u0ca1\u0cc1", script: "\u0c95\u0ca8\u0ccd\u0ca8\u0ca1" },
              { lang: "Marathi", text: "\u092d\u093e\u0909, Dockerize \u0915\u0930", script: "\u092e\u0930\u093e\u0920\u0940" },
              { lang: "Malayalam", text: "\u0d1a\u0d47\u0d1f\u0d4d\u0d1f\u0d3e, Dockerize \u0d1a\u0d46\u0d2f\u0d4d\u0d2f\u0d42", script: "\u0d2e\u0d32\u0d2f\u0d3e\u0d33\u0d02" },
            ].map((item, i) => (
              <FadeInSection key={i} delay={i * 0.08}>
                <div style={{ display: "flex", alignItems: "center", gap: "20px", justifyContent: "center" }}>
                  <span style={{ color: "var(--text-secondary)", fontSize: "0.8rem", width: "80px", textAlign: "right", opacity: 0.5 }}>{item.script}</span>
                  <span style={{ fontSize: "clamp(1.3rem, 3vw, 2rem)", fontWeight: 600, color: "var(--text-primary)" }}>{item.text}</span>
                  <span style={{ color: "var(--accent)", fontSize: "0.8rem", width: "80px", textAlign: "left", opacity: 0.7 }}>{item.lang}</span>
                </div>
              </FadeInSection>
            ))}
          </div>
          <FadeInSection delay={0.8}>
            <p style={{ color: "var(--text-secondary)", marginTop: "48px", fontSize: "1rem" }}>
              + 13 more languages. All powered by <span style={{ color: "var(--accent)" }}>Sarvam AI</span>.
            </p>
          </FadeInSection>
        </div>
      </section>

      {/* ─── FOOTER ─── */}
      <footer style={{ padding: "48px 0", borderTop: "1px solid var(--border)", textAlign: "center" }}>
        <div className="container">
          <p style={{ color: "var(--text-secondary)", fontSize: "0.9rem", margin: "0 0 8px" }}>
            Built with ❤️ from India by{" "}
            <a href="https://github.com/madhavkapila" target="_blank" rel="noopener noreferrer" style={{ color: "var(--accent)", textDecoration: "none" }}>
              Madhav Kapila
            </a>
          </p>
          <p style={{ color: "var(--text-secondary)", fontSize: "0.8rem", margin: 0, opacity: 0.6 }}>
            Apache-2.0 License · v0.1.0
          </p>
        </div>
      </footer>

      <style dangerouslySetInnerHTML={{ __html: `
        @keyframes blink { 0%, 100% { opacity: 1; } 50% { opacity: 0; } }
        html { scroll-behavior: smooth; }
        a:hover { color: var(--accent) !important; }
      ` }} />
    </main>
  );
}
