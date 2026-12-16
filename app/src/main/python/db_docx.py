import csv, os, re, sqlite3, threading, time, zipfile

def _x(s):
  t = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", str(s or "")).strip()
  return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")

def _wp(runs, sp=110):
  out = [f'<w:p><w:pPr><w:spacing w:after="{sp}"/></w:pPr>']
  for tx, b, col, sz in runs:
    rp = (("<w:b/>" if b else "") + (f'<w:color w:val="{col}"/>' if col else "") +
          (f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>' if sz else ""))
    out.append(f'<w:r>{f"<w:rPr>{rp}</w:rPr>" if rp else ""}<w:t xml:space="preserve">{_x(tx)}</w:t></w:r>')
  out.append("</w:p>")
  return "".join(out)

def _wt(hdrs, rows):
  bd = "<w:tblBorders>" + "".join(
    f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
    for s in ("top", "left", "bottom", "right", "insideH", "insideV")
  ) + "</w:tblBorders>"
  out = [f'<w:tbl><w:tblPr><w:tblW w:w="5000" w:type="pct"/>{bd}</w:tblPr>']
  out.append("<w:tr>" + "".join(
    f'<w:tc><w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="111827"/></w:tcPr>{_wp([(h, True, "FBBF24", 18)], 40)}</w:tc>'
    for h in hdrs
  ) + "</w:tr>")
  for i, r in enumerate(rows):
    bg = "F8FAFC" if i % 2 else "FFFFFF"
    out.append("<w:tr>" + "".join(
      f'<w:tc><w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="{bg}"/></w:tcPr>{_wp([(c, False, "1E293B", 18)], 40)}</w:tc>'
      for c in r
    ) + "</w:tr>")
  out.append("</w:tbl>")
  return "".join(out)

class DatabaseEko:
  def __init__(self, base_dir):
    self.base_dir = base_dir
    os.makedirs(self.base_dir, exist_ok=True)
    self.db_path = os.path.join(base_dir, "ekookna_niemcy_de.db")
    self.lk = threading.Lock()
    self.bd, self.bp, self.bm, self.qok = set(), set(), set(), set()
    self._init_db()

  def _conn(self):
    c = sqlite3.connect(self.db_path, timeout=30)
    c.execute("PRAGMA journal_mode=WAL;")
    return c

  def _init_db(self):
    with self.lk, self._conn() as c:
      c.executescript("""
        CREATE TABLE IF NOT EXISTS aziende (
          piva TEXT PRIMARY KEY, dominio TEXT, azienda TEXT, tipo TEXT,
          score INTEGER, priorita TEXT, fonte TEXT, email TEXT, email2 TEXT,
          hrb TEXT, whatsapp TEXT, telefono TEXT, social TEXT, citta TEXT,
          zona TEXT, macro TEXT, prodotti TEXT, marchi TEXT,
          sito TEXT, sessione_id TEXT, data_ora TEXT
        );
        CREATE TABLE IF NOT EXISTS domini_visti (dominio TEXT PRIMARY KEY);
        CREATE TABLE IF NOT EXISTS query_fatte (qkey TEXT PRIMARY KEY);
      """)
      for (d,) in c.execute("SELECT dominio FROM domini_visti"): self.bd.add(d)
      for (q,) in c.execute("SELECT qkey FROM query_fatte"): self.qok.add(q)
      for p, d, m in c.execute("SELECT piva, dominio, email FROM aziende"):
        if p: self.bp.add(p)
        if d: self.bd.add(d)
        if m: self.bm.add(m)

  def dominio_nuovo(self, dom):
    with self.lk:
      if not dom or dom in self.bd: return False
      self.bd.add(dom)
      try:
        with self._conn() as c: c.execute("INSERT OR IGNORE INTO domini_visti VALUES (?)", (dom,))
      except Exception: pass
      return True

  def segna_query(self, qk):
    with self.lk:
      self.qok.add(qk)
      try:
        with self._conn() as c: c.execute("INSERT OR IGNORE INTO query_fatte VALUES (?)", (qk,))
      except Exception: pass

  def salva_azienda(self, d, sid):
    with self.lk:
      pv, ml = d["piva"].upper(), d["email"].lower()
      if pv in self.bp or (not ml.startswith("formularz@") and ml in self.bm): return False
      self.bp.add(pv)
      if not ml.startswith("formularz@"): self.bm.add(ml)
      self.bd.add(d["dominio"])
      with self._conn() as c:
        c.execute("INSERT OR IGNORE INTO aziende VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
          pv, d["dominio"], d["azienda"], d["tipo"], d["score"], d["priorita"],
          d["fonte"], ml, d["email2"], d["hrb"], d["whatsapp"], d["telefono"],
          d["social"], d["citta"], d["zona"], d["macro"], d["prodotti"],
          d["marchi"], d["sito"], sid, time.strftime("%d/%m/%Y %H:%M")
        ))
      return True

  def conta_storico(self):
    with self.lk, self._conn() as c:
      az = c.execute("SELECT COUNT(*) FROM aziende").fetchone()[0]
      dm = c.execute("SELECT COUNT(*) FROM domini_visti").fetchone()[0]
      return az, max(dm, len(self.bd))

  def leggi_sessione(self, sid):
    cols = ("piva", "dominio", "azienda", "tipo", "score", "priorita", "fonte", "email",
            "email2", "hrb", "whatsapp", "telefono", "social", "citta", "zona",
            "macro", "prodotti", "marchi", "sito", "sessione_id", "data_ora")
    with self.lk, self._conn() as c:
      rows = c.execute("SELECT * FROM aziende WHERE sessione_id=? ORDER BY score DESC", (sid,)).fetchall()
    return [dict(zip(cols, r)) for r in rows]

def crea_report_docx_csv(db, sid, st):
  leads = db.leggi_sessione(sid)
  rdir = os.path.join(db.base_dir, "reports")
  os.makedirs(rdir, exist_ok=True)
  p_docx = os.path.join(rdir, f"Raport_EkoOkna_NIEMCY_DE_{sid}.docx")
  p_csv = os.path.join(rdir, f"Klienci_EkoOkna_NIEMCY_DE_{sid}.csv")
  tot_az, tot_dm = db.conta_storico()
  gmbh_n = sum(1 for x in leads if x["tipo"] != "FIRMA")
  de_n = sum(1 for x in leads if x["piva"].startswith("DE") and len(x["piva"]) == 11)

  body = [
    _wp([("RAPORT WYSZUKIWANIA KLIENTÓW B2B — EKO-OKNA NIEMCY (16 LANDÓW)", True, "B45309", 30)], 160),
    _wp([("ID Sesji: ", True, "1E293B", 20), (f"{sid}  |  Start: {st.get('inizio','-')}  |  Koniec: {time.strftime('%d/%m/%Y %H:%M')}", False, "334155", 20)]),
    _wp([("Nowi klienci B2B w sesji: ", True, "059669", 22), (f"{len(leads)}  (Z pełnym NIP UE DE: {de_n} | Spółki GmbH/KG/AG: {gmbh_n})", True, "1E293B", 21)]),
    _wp([("Przeskanowane strony: ", True, "1E293B", 20), (f"{st.get('letti',0)}  |  Resety IP: {st.get('rot',0)}  |  Cała baza Niemcy: {tot_az} ({tot_dm} zapamiętanych domen)", False, "334155", 20)], 200),
    _wp([("1. Podział według landów (Bundesländer)", True, "B45309", 25)], 110),
  ]
  aree = {}
  for x in leads: aree[x["macro"] or "Niemcy"] = aree.get(x["macro"] or "Niemcy", 0) + 1
  if aree:
    body.append(_wt(["Region / Bundesland", "Liczba nowych klientów"], [[k, str(v)] for k, v in sorted(aree.items(), key=lambda i: -i[1])]))
  else:
    body.append(_wp([("Brak nowych klientów zapisanych w tej sesji.", False, "64748B", 20)]))

  if leads:
    body.append(_wp([("2. Tabela najlepszych klientów B2B z sesji", True, "B45309", 25)], 130))
    body.append(_wt(["Score", "Firma", "NIP UE (USt-IdNr.)", "E-mail", "Telefon / WA", "PLZ Miasto / Land"],
      [[f"{x['score']} ({x['tipo']})", x["azienda"][:30], x["piva"], x["email"], x["whatsapp"] or x["telefono"] or "-", (x["citta"] or f"{x['zona']} [{x['macro']}]")[:28]] for x in leads[:120]]))
    body.append(_wp([("3. Szczegółowe karty klientów (Niemcy)", True, "B45309", 25)], 130))
    for i, x in enumerate(leads, 1):
      body.append(_wp([(f"{i}. {x['azienda']} — Score {x['score']}/100 [{x['priorita']}]", True, "0F172A", 22)], 50))
      hr_s = f"  |  Rejestr/Steuer: {x['hrb']}" if x["hrb"] else ""
      body.append(_wp([("USt-IdNr. (NIP UE): ", True, None, 19), (f"{x['piva']}{hr_s}  |  Forma: {x['tipo']}  |  Źródło: {x['fonte']}", False, None, 19)], 35))
      em = x["email"] + (f"  |  E-mail 2: {x['email2']}" if x["email2"] else "")
      body.append(_wp([("E-mail: ", True, None, 19), (em, False, "0369A1", 19)], 35))
      body.append(_wp([("Kontakt i siedziba: ", True, None, 19), (f"Tel: {x['telefono'] or 'Brak'} | WA: {x['whatsapp'] or 'Brak'} | {x['citta'] or x['zona']} ({x['macro']})", False, None, 19)], 35))
      mk = x["prodotti"] + (f" | Marki/Systemy: {x['marchi']}" if x["marchi"] else "") + (f" | Social: {x['social']}" if x["social"] else "")
      body.append(_wp([("Profil i WWW: ", True, None, 19), (f"{mk} | {x['sito']}", False, "475569", 19)], 140))
    body.append(_wp([("4. Lista numerów USt-IdNr. (DE) do szybkiej weryfikacji w SWD", True, "B45309", 25)], 90))
    for x in leads:
      body.append(_wp([(f"{x['piva']}" + (f"  [{x['hrb']}]" if x["hrb"] else "") + f"  —  {x['azienda']} ({x['citta'] or x['zona']})", False, "1E293B", 19)], 25))

  d_xml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>' + "".join(body) + '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="900" w:right="900" w:bottom="900" w:left="900"/></w:sectPr></w:body></w:document>'
  c_xml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default ContentType="application/vnd.openxmlformats-package.relationships+xml" Extension="rels"/><Default ContentType="application/xml" Extension="xml"/><Override ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml" PartName="/word/document.xml"/><Override ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml" PartName="/word/styles.xml"/></Types>'
  r_xml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Target="word/document.xml" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument"/></Relationships>'
  wr_xml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Target="styles.xml" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles"/></Relationships>'
  s_xml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="20"/></w:rPr></w:style></w:styles>'
  with zipfile.ZipFile(p_docx, "w", zipfile.ZIP_DEFLATED) as zf:
    zf.writestr("[Content_Types].xml", c_xml); zf.writestr("_rels/.rels", r_xml)
    zf.writestr("word/_rels/document.xml.rels", wr_xml); zf.writestr("word/styles.xml", s_xml); zf.writestr("word/document.xml", d_xml)

  with open(p_csv, "w", newline="", encoding="utf-8-sig") as fc:
    w = csv.writer(fc)
    w.writerow(["Score", "Priorytet", "Forma_Prawna", "Firma", "USt_IdNr_DE", "HRB_Steuernummer", "Email", "Email_2", "WhatsApp", "Telefon", "Social", "PLZ_Miasto", "Strefa", "Bundesland", "Produkty_PL", "Systemy_Marki", "Strona_WWW"])
    for x in leads: w.writerow([x["score"], x["priorita"], x["tipo"], x["azienda"], x["piva"], x["hrb"], x["email"], x["email2"], x["whatsapp"], x["telefono"], x["social"], x["citta"], x["zona"], x["macro"], x["prodotti"], x["marchi"], x["sito"]])
  return f"{p_docx}|{p_csv}"
