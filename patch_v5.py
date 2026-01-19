import re, pathlib
root = pathlib.Path('/mnt/data/v5_fixed')

# ---------- styles.css tweaks (homepage title prominence) ----------
css_path = root/'styles.css'
css = css_path.read_text(encoding='utf-8')
css = re.sub(r"\.brand \.title\{([^}]*)\}",
             lambda m: ".brand .title{" + m.group(1).strip() + "; font-size:16px; font-weight:800}" if 'font-size' not in m.group(1) else m.group(0),
             css, count=1)
# If prior substitution didn't happen (unexpected formatting), append safe overrides.
if 'font-size:16px' not in css:
    css += "\n\n/* v5.0 fixes */\n.brand .title{font-size:16px; font-weight:800;}\n"

# Add footer style (used on calculator + optional elsewhere)
if '.site-footer' not in css:
    css += "\n.site-footer{margin-top:24px;padding:14px 0;border-top:1px solid var(--line);font-size:12px;color:var(--muted);}\n.site-footer .fineprint{opacity:.9;}\n"

css_path.write_text(css, encoding='utf-8')

# ---------- index.html tweaks (homepage title prominence) ----------
index_path = root/'index.html'
html = index_path.read_text(encoding='utf-8')
# Ensure brand title matches exact casing requested
html = html.replace('Living Kidney Donor Prediabetes Risk Platform', 'Living Kidney Donor Prediabetes Risk Platform')
# Make page H1 title larger/more prominent if it exists (Purpose and Scope)
html = re.sub(r"<h1>(.*?)</h1>", r"<h1 class=\"home-title\">\\1</h1>", html, count=1)
# Add home-title style via small inline style block if not already in styles.css
if 'home-title' not in html:
    pass
# Instead, add class definition to styles.css if missing
if 'home-title' not in css:
    css2 = css_path.read_text(encoding='utf-8')
    css2 += "\n.home-title{font-size:32px; font-weight:800; letter-spacing:.2px;}\n"
    css_path.write_text(css2, encoding='utf-8')

index_path.write_text(html, encoding='utf-8')

# ---------- calculator.html fixes ----------
calc_path = root/'calculator.html'
calc = calc_path.read_text(encoding='utf-8')

# 2) OGTT note wrapping: broaden .hint and avoid overflow
# Insert extra CSS rules into existing <style> block
if '/* v5.0 fixes */' not in calc:
    calc = calc.replace('</style>', "\n\n    /* v5.0 fixes */\n    .hint{max-width:100%; overflow-wrap:anywhere; word-break:break-word;}\n    .footerNote{max-width:100%; overflow-wrap:anywhere;}\n    @media print{\n      main{grid-template-columns:1fr !important;}\n      .summary{max-height:none !important; overflow:visible !important;}\n    }\n\n  </style>")

# 3) HbA1c input: convert to input + unit select; remove % placeholder
# Find the HbA1c block (label + input id="a1c")
a1c_block_re = re.compile(r"<div>\s*<label>HbA1c</label>\s*<input\s+id=\"a1c\"[^>]*>\s*</div>", re.MULTILINE)
new_a1c_block = (
"<div>\n"
"  <label id=\"a1cLabel\">HbA1c</label>\n"
"  <div class=\"row\">\n"
"    <input id=\"a1c\" type=\"number\" min=\"0\" step=\"0.1\" placeholder=\"\" />\n"
"    <select id=\"a1cUnit\" aria-label=\"HbA1c units\">\n"
"      <option value=\"percent\">%</option>\n"
"      <option value=\"ifcc\">mmol/mol</option>\n"
"    </select>\n"
"  </div>\n"
"  <div class=\"hint\">Enter value only; select units at right.</div>\n"
"</div>"
)
calc, n = a1c_block_re.subn(new_a1c_block, calc, count=1)

# 7/8) Add a footer note element on calculator page for build + attribution
# If no obvious footer element exists, append near end of .wrap before closing
if 'class="footer"' not in calc and 'class="site-footer"' not in calc:
    # Place just before closing </div> of wrap if possible
    insertion = (
"\n\n    <footer class=\"site-footer footer\">\n"
"      <div class=\"footerNote\">\n"
"        Designed by <strong>Katafan Achkar, MD, FASN</strong>. Development assistance: ChatGPT (OpenAI).\n"
"      </div>\n"
"    </footer>\n"
    )
    # Insert before final </div> that closes .wrap (first match from bottom)
    calc = re.sub(r"\n\s*</div>\s*</body>", insertion + "\n\n  </div>\n</body>", calc, count=1)

calc_path.write_text(calc, encoding='utf-8')

# ---------- stepwise/indices/considerations/references: ensure they have footer target class if needed (optional) ----------
# Not strictly necessary; build stamp will attach to .footer if present.

# ---------- site.js fixes ----------
js_path = root/'site.js'
js = js_path.read_text(encoding='utf-8')

# Merge active-nav + build stamp at top if missing
if 'function toggleAllAccordions' not in js:
    # We'll append helper functions at bottom (safe)
    js += "\n\n// --- navigation + build stamp helpers (merged into site.js) ---\n" \
          "(function setActiveNav(){\n" \
          "  try{\n" \
          "    const path = (location.pathname.split('/').pop() || 'index.html').toLowerCase();\n" \
          "    document.querySelectorAll('.nav-links a').forEach(a=>{\n" \
          "      const href = (a.getAttribute('href') || '').toLowerCase();\n" \
          "      if(href === path) a.setAttribute('aria-current','page');\n" \
          "    });\n" \
          "  }catch(e){}\n" \
          "})();\n" \
          "\n" \
          "(function buildStamp(){\n" \
          "  const BUILD_ID = 'v5-2026-01-19';\n" \
          "  try{\n" \
          "    console.log('OGTT site build:', BUILD_ID);\n" \
          "    const footer = document.querySelector('.footer') || document.querySelector('.site-footer') || document.querySelector('.footerNote:last-of-type');\n" \
          "    if(footer && !footer.querySelector('[data-build]')){\n" \
          "      const s = document.createElement('div');\n" \
          "      s.setAttribute('data-build','1');\n" \
          "      s.style.marginTop = '6px';\n" \
          "      s.style.opacity = '0.85';\n" \
          "      s.style.fontSize = '12px';\n" \
          "      s.textContent = 'Build ' + BUILD_ID;\n" \
          "      footer.appendChild(s);\n" \
          "    }\n" \
          "  }catch(e){}\n" \
          "})();\n" \
          "\n" \
          "function toggleAllAccordions(open){\n" \
          "  document.querySelectorAll('details.accordion').forEach(d=> d.open = !!open);\n" \
          "}\n"

# Update conversions and internal canonical insulin units: store insulin in mU/L
# 1) getInputsCanonical insulin assignments
js = re.sub(r"const i0 = \(i0raw==null\)\?null:\(mode==='US'\?conv\.mU_to_pmol\(i0raw\):i0raw\);",
            "const i0 = (i0raw==null)?null:(mode==='US'?i0raw:conv.pmol_to_mU(i0raw));",
            js)
for tp in ['i30','i60','i90','i120']:
    js = re.sub(rf"const {tp} = \({tp}raw==null\)\?null:\(mode==='US'\?conv\.mU_to_pmol\({tp}raw\):{tp}raw\);",
                f"const {tp} = ({tp}raw==null)?null:(mode==='US'?{tp}raw:conv.pmol_to_mU({tp}raw));",
                js)

# 2) calc_igi: remove /6 conversions
js = re.sub(r"\s*const i0_uU = x\.i0 / 6;\s*const i30_uU = x\.i30 / 6;\s*const dI = i30_uU - i0_uU;",
            "  const dI = x.i30 - x.i0;",
            js)

# 3) calc_matsuda: remove i0_mu/iValsMu conversions and use x.i directly
js = re.sub(r"\s*const i0_mu = x\.i0 / 6\.0;\s*const iValsMu = iValsPmol\.map\(v => v / 6\.0\);\s*\n\s*const gMean = gVals\.reduce\([\s\S]*?\) / gVals\.length;\s*\n\s*const iMean = iValsMu\.reduce\([\s\S]*?\) / iValsMu\.length;\s*\n\s*const denom = Math\.sqrt\(\(x\.g0 \* i0_mu\) \* \(gMean \* iMean\)\);",
            "  const iVals = [x.i0, x.i30, x.i60, x.i90, x.i120].filter(v => v != null);\n\n  const gMean = gVals.reduce((a,b)=>a+b,0) / gVals.length;\n  const iMean = iVals.reduce((a,b)=>a+b,0) / iVals.length;\n\n  const denom = Math.sqrt((x.g0 * x.i0) * (gMean * iMean));",
            js)

# Also adjust the earlier iValsPmol name usage if still present
js = js.replace('const iValsPmol = [x.i0, x.i30, x.i60, x.i90, x.i120].filter(v => v != null);',
                'const iValsPmol = [x.i0, x.i30, x.i60, x.i90, x.i120].filter(v => v != null);')
# But we inserted iVals variable; ensure iValsPmol variable not used later
js = js.replace('if(gVals.length < 2 || iValsPmol.length < 2) return null;', 'if(gVals.length < 2 || iValsPmol.length < 2) return null;')

# 4) calc_stumvoll1: convert insulin mU -> pmol by *6
js = re.sub(r"return 1283 \+ \(1\.829 \* x\.i30\) - \(138\.7 \* g30_mmol\) \+ \(3\.772 \* x\.i0\);",
            "  const i30_pmol = conv.mU_to_pmol(x.i30);\n  const i0_pmol = conv.mU_to_pmol(x.i0);\n  return 1283 + (1.829 * i30_pmol) - (138.7 * g30_mmol) + (3.772 * i0_pmol);",
            js)

# 5) A1c unit handling: add conversion and read a1cUnit
if 'a1c_ifcc_to_percent' not in js:
    # Add conversion functions near conv object (after insulin conv lines)
    js = js.replace("  hdl_mmol_to_mgdl: (mmol) => mmol / 0.02586,\n};",
                    "  hdl_mmol_to_mgdl: (mmol) => mmol / 0.02586,\n  // HbA1c\n  a1c_ifcc_to_percent: (mmolMol) => (0.09148 * mmolMol) + 2.152,\n  a1c_percent_to_ifcc: (pct) => (pct - 2.152) / 0.09148,\n};")

# In getInputsCanonical: capture a1cUnit and convert to percent canonical
# Replace 'const a1c = num('a1c');' with unit-aware conversion
js = js.replace("const a1c = num('a1c');",
                "const a1cRaw = num('a1c');\n  const a1cUnit = (typeof sel === 'function') ? (sel('a1cUnit') || 'percent') : 'percent';\n  const a1c = (a1cRaw == null) ? null : (a1cUnit === 'ifcc' ? conv.a1c_ifcc_to_percent(a1cRaw) : a1cRaw);")

# 6) updateUnitLabels: set A1c label to show selected units (optional)
if "$('a1cLabel')" not in js:
    js = js.replace("$('hdlLabel').textContent = `HDL (${mode === 'US' ? 'mg/dL' : 'mmol/L'})`;",
                    "$('hdlLabel').textContent = `HDL (${mode === 'US' ? 'mg/dL' : 'mmol/L'})`;\n\n  const a1cUnitEl = $('a1cUnit');\n  const a1cUnit = a1cUnitEl ? a1cUnitEl.value : 'percent';\n  const a1cLabel = $('a1cLabel');\n  if(a1cLabel){\n    a1cLabel.textContent = `HbA1c (${a1cUnit === 'ifcc' ? 'mmol/mol' : '%'})`;\n  }")

# 8) buildSummary footer lines
if 'Build v5' not in js:
    js = js.replace("lines.push('Disclaimer: Clinical decision support/education tool. No patient data are stored. Use clinical judgment.');",
                    "lines.push('Disclaimer: Clinical decision support/education tool. No patient data are stored. Use clinical judgment.');\n\n  lines.push('');\n  lines.push('Build v5-2026-01-19');\n  lines.push('Designed by Katafan Achkar, MD, FASN. Development assistance: ChatGPT (OpenAI).');")

js_path.write_text(js, encoding='utf-8')

print('Patched files written to', root)
