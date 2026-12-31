<style>
    :root {
      --bg: #0c0b0a;
      --surf: #151311;
      --surf2: #1f1c19;
      --border: rgba(255, 245, 230, 0.10);
      --text: #f5f2ed;
      --muted: #a39b90;
      --accent: #c8a26a;
      --accent-dark: #14110d;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
    body {
      background: var(--bg);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, sans-serif;
      line-height: 1.48;
      padding: 16px 14px 104px;
      max-width: 520px;
      margin: 0 auto;
    }
    .top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
    .tag { font-size: 11px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--accent); font-weight: 700; }
    .pill { font-size: 12px; color: var(--muted); border: 1px solid var(--border); padding: 4px 10px; border-radius: 999px; }
    h1 { font-size: 25px; font-weight: 800; letter-spacing: -0.02em; margin-bottom: 6px; }
    .sub { font-size: 14.5px; color: var(--muted); margin-bottom: 18px; }
    .sec-title { font-size: 12px; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); font-weight: 700; margin: 18px 0 10px; }
    .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 9px; }
    .opt {
      background: var(--surf);
      border: 1.5px solid var(--border);
      border-radius: 13px;
      padding: 13px 12px;
      color: var(--text);
      text-align: left;
      cursor: pointer;
      transition: 0.12s ease;
    }
    .opt.active { border-color: var(--accent); background: rgba(200, 162, 106, 0.12); }
    .opt-name { font-size: 14.5px; font-weight: 700; margin-bottom: 3px; }
    .opt-meta { font-size: 12px; color: var(--muted); font-variant-numeric: tabular-nums; }
    .chips { display: flex; flex-wrap: wrap; gap: 8px; }
    .chip {
      background: var(--surf);
      border: 1.5px solid var(--border);
      color: var(--text);
      border-radius: 999px;
      padding: 8px 13px;
      font-size: 13.5px;
      font-weight: 600;
      cursor: pointer;
    }
    .chip.active { border-color: var(--accent); background: var(--accent); color: var(--accent-dark); }
    .field {
      width: 100%;
      background: var(--surf);
      border: 1.5px solid var(--border);
      border-radius: 12px;
      padding: 12px 13px;
      color: var(--text);
      font-size: 15px;
      font-family: inherit;
      outline: none;
      margin-bottom: 10px;
    }
    .field:focus { border-color: var(--accent); }
    .summary {
      background: var(--surf);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 14px;
      margin-top: 16px;
      font-size: 13.5px;
      color: var(--muted);
    }
    .summary b { color: var(--text); }
    .dock {
      position: fixed;
      left: 0; right: 0; bottom: 0;
      background: rgba(12, 11, 10, 0.94);
      border-top: 1px solid var(--border);
      padding: 12px 14px;
      backdrop-filter: blur(10px);
    }
    .dock-in { max-width: 520px; margin: 0 auto; display: flex; align-items: center; justify-content: space-between; gap: 12px; }
    .price-lbl { font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.06em; }
    .price-val { font-size: 19px; font-weight: 800; color: var(--accent); font-variant-numeric: tabular-nums; }
    .cta {
      background: var(--accent);
      color: var(--accent-dark);
      border: none;
      border-radius: 12px;
      padding: 13px 18px;
      font-size: 14.5px;
      font-weight: 800;
      cursor: pointer;
    }
    .done-box {
      background: var(--surf);
      border: 1.5px solid var(--accent);
      border-radius: 16px;
      padding: 20px;
      margin-top: 18px;
      display: none;
    }
    .done-box h2 { font-size: 19px; margin-bottom: 8px; color: var(--accent); }
    .done-box pre {
      background: #0c0b0a;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 12px;
      font-size: 13px;
      white-space: pre-wrap;
      color: var(--text);
      margin: 12px 0;
      font-family: inherit;
    }
  footer a{color:inherit}</style>
