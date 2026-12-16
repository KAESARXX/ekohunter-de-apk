import base64, gc, html, json, os, random, re, socket, threading, time, urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup
import dati_de as D
from db_docx import DatabaseEko, crea_report_docx_csv
try:
  import urllib3
  urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
except Exception:
  pass

class EkoEngine:
  def __init__(self, base_dir):
    self.base_dir = base_dir
    self.db = DatabaseEko(base_dir)
    self.running, self.stop_ev, self.lk, self.tls = False, threading.Event(), threading.Lock(), threading.local()
    self.stato, self.ip, self.modo = "Gotowy (16 landów DE)", "Sprawdzanie...", "TURBO NIEMCY 9-ŹRÓDEŁ"
    self.rot = self.sal = self.srl = self.letti = 0
    self.onda = 1
    self.sid, self.inizio, self.query, self.docx = "", "", "-", ""
    self.tor_px, self.leads, self.logs, self.mem_d = None, [], [], set()
    self.extra_z, self.miasta_de = [], []
    self.cd, self.vu = {k: 0 for k in D.ENG}, {k: 0 for k in D.ENG}
    self.ss = {k: requests.Session() for k in D.ENG}
    self.rx_m = re.compile(r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,7}\b")
    self.rx_o = re.compile(r"\b([a-zA-Z0-9._%+-]+)\s*(?:\[at\]|\(at\)|\[ät\]|\(ät\)|\s+at\s+)\s*([a-zA-Z0-9.-]+\.[a-zA-Z]{2,7})\b", re.I)
    self.rx_cf = re.compile(r'(?:data-cfemail="|email-protection#)([0-9a-fA-F]{10,120})')
    self.rx_wa = re.compile(r"(?:wa\.me/|whatsapp\.com/send\?[^\"'<>]*phone=)\+?(\d{9,15})", re.I)
    self.rx_fb = re.compile(r"https?://(?:www\.|de-de\.)?(facebook|instagram)\.com/([a-zA-Z0-9._\-]{3,45})", re.I)
    self.rx_u = re.compile(r"https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,6}(?:/[^\s\"'<>\\]*)?")
    self.rx_ust = re.compile(r"\bDE[\s\.\-]*(\d[\d\s\.\-]{7,12}\d)(?:\-\d{5})?\b", re.I)
    self.rx_hrb = re.compile(r"\b(HR[AB][\s\.\-:]*\d{2,7}[A-Z]?)\b", re.I)
    self.rx_stnr = re.compile(r"(?:steuernummer|st\.?\-?nr\.?)[\s:\.]*(\d{2,3}[\s/\-]\d{3}[\s/\-]\d{4,6})\b", re.I)
    self.rx_tel = re.compile(r"(?:\+49[\s\.\-\(\)]*0?[\d\s\.\-\(\)/]{8,15}\d|\b0[1-9]\d{1,4}[\s\.\-/]?\d{3,8}(?:[\s\.\-/]?\d{1,5})?\b)")
    self.rx_plz = re.compile(r"\b(\d{5})\s+([A-ZÄÖÜ][a-zA-ZäöüÄÖÜß\-\s]{2,26})\b")
    self.rx_soc = re.compile(r"\b(?:GmbH\s*&\s*Co\.?\s*KG|GmbH|UG\s*\(haftungsbeschränkt\)|AG|OHG|KG|GbR|e\.?\s*K\.?)\b", re.I)
    threading.Thread(target=self._boot, daemon=True).start()

  def log(self, m):
    with self.lk: self.logs.insert(0, f"[{time.strftime('%H:%M:%S')}] {m}"); del self.logs[35:]

  def _port(self, p):
    try:
      with socket.create_connection(("127.0.0.1", p), timeout=1.0): return True
    except Exception: return False

  def _boot(self):
    if self._port(9050):
      px = {"http": "socks5h://127.0.0.1:9050", "https": "socks5h://127.0.0.1:9050"}
      try:
        r = requests.get("https://api.ipify.org", proxies=px, timeout=5)
        if r.status_code == 200: self.tor_px, self.ip, self.modo = px, r.text.strip(), "TOR ORBOT + NIEMCY"
      except Exception: pass
    if not self.tor_px:
      self.modo = "TURBO NIEMCY (16 LANDÓW)"
      try: self.ip = requests.get("https://api.ipify.org", timeout=5).text.strip()
      except Exception: self.ip = "5G / WiFi"

    fc = os.path.join(self.base_dir, "staedte_de_2056.json")
    if not os.path.isfile(fc):
      for cu in D.CITIES_URLS:
        try:
          r = requests.get(cu, timeout=12)
          if r.status_code == 200 and len(r.text) > 25000:
            data = r.json()
            out = []
            for it in data:
              nm = (it.get("name") or "").strip()
              st = (it.get("state") or "Niemcy").strip()
              pop = int(str(it.get("population") or "0").replace(",", "").replace(".", "") or 0)
              if nm and len(nm) > 2: out.append((pop, nm, st))
            out.sort(key=lambda x: -x[0])
            with open(fc, "w", encoding="utf-8") as f:
              json.dump([[n, s] for _, n, s in out], f)
            break
        except Exception: continue
    if os.path.isfile(fc):
      try:
        self.miasta_de = json.load(open(fc, encoding="utf-8"))
        self.log(f"Baza miast DE aktywna: {len(self.miasta_de)} miast we wszystkich 16 landach!")
      except Exception: pass

  def sblocca_ip(self, mot="Ręczny"):
    self.rot += 1
    if self._port(9050) and self._port(9051):
      try:
        with socket.create_connection(("127.0.0.1", 9051), timeout=3) as s: s.sendall(b'AUTHENTICATE ""\r\nSIGNAL NEWNYM\r\nQUIT\r\n')
        time.sleep(2)
      except Exception: pass
    with self.lk:
      for k in D.ENG:
        try: self.ss[k].close()
        except Exception: pass
        self.ss[k], self.cd[k], self.vu[k] = requests.Session(), 0, 0
    try: self.ip = requests.get("https://api.ipify.org", proxies=self.tor_px, timeout=4).text.strip()
    except Exception: pass
    self.log(f"RESET SILNIKÓW #{self.rot} ({mot}) -> IP {self.ip}")

  def _ses(self):
    n = getattr(self.tls, "n", 0) + 1; s = getattr(self.tls, "s", None)
    if not s or n > 40:
      if s:
        try: s.close()
        except Exception: pass
      s = self.tls.s = requests.Session(); n = 1
    self.tls.n = n; return s

  @staticmethod
  def host(u):
    try:
      s = u.strip().lower()
      h = urlparse(s if s.startswith(("http://", "https://")) else "https://" + s).netloc.split(":")[0]
      return h[4:] if h.startswith("www.") else h
    except Exception: return ""

  @staticmethod
  def de_ust_ok(d9):
    if not d9.isdigit() or len(d9) != 9 or d9[0] == "0" or len(set(d9)) == 1:
      return False
    p = 10
    for i in range(8):
      s = (int(d9[i]) + p) % 10
      if s == 0: s = 10
      p = (2 * s) % 11
    chk = (11 - p) % 10
    return chk == int(d9[8])

  def estrai_fiscale_de(self, txt, dom):
    hrb_m = self.rx_hrb.search(txt)
    st_m = self.rx_stnr.search(txt)
    extra = (hrb_m.group(1).upper() if hrb_m else "") or (f"StNr:{st_m.group(1)}" if st_m else "")
    fallback_de = None
    for m in self.rx_ust.findall(txt):
      d9 = re.sub(r"\D", "", m)
      if len(d9) == 9:
        if self.de_ust_ok(d9):
          return f"DE{d9}", extra, True
        if d9[0] != "0" and fallback_de is None:
          fallback_de = f"DE{d9}"
    if fallback_de:
      return fallback_de, extra, True
    if extra:
      return f"DE-REG-{re.sub(r'[^A-Z0-9]', '', extra.upper())[:14]}-{dom[:12].upper()}", extra, False
    return f"BRAK-UST-{dom[:24].upper()}", "", False

  @staticmethod
  def _hdr():
    return {
      "User-Agent": random.choice(D.UAS),
      "Accept-Language": "de-DE,de;q=0.9,en-US;q=0.7,en;q=0.6",
      "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }

  def _end(self, k, rn, force=False):
    with self.lk:
      if force or rn == 0:
        self.vu[k] = 4 if force else self.vu[k] + 1
        if self.vu[k] >= 4:
          try: self.ss[k].close()
          except Exception: pass
          self.ss[k], self.vu[k], self.cd[k] = requests.Session(), 0, time.time() + 75
      else: self.vu[k] = 0

  def _flt(self, raw, src):
    out = []
    for u in raw:
      if not u: continue
      u = u.strip()
      if not u.lower().startswith("http"):
        if "." in u and "@" not in u and " " not in u: u = "https://" + u
        else: continue
      ul = u.lower()
      if any(s in ul for s in D.SD): continue
      h = self.host(u)
      if not h or len(h) < 4 or "." not in h or h.endswith(D.SE): continue
      with self.lk:
        if h in self.mem_d or h in self.db.bd: continue
        self.mem_d.add(h)
      out.append((u, h, src))
    return out

  def _ext_any(self, txt, k):
    raw = list(self.rx_u.findall(txt))
    sp = BeautifulSoup(txt, "html.parser")
    for a in sp.find_all("a", href=True):
      h = a["href"]
      if "RU=" in h:
        try: h = urllib.parse.unquote(h.split("RU=")[1].split("/")[0])
        except Exception: pass
      elif "uddg=" in h:
        try: h = urllib.parse.parse_qs(urlparse(h).query).get("uddg", [h])[0]
        except Exception: pass
      elif "bing.com/ck/a" in h and "u=" in h:
        try:
          v = urllib.parse.parse_qs(urlparse(h).query).get("u", [""])[0]
          if v.startswith("a1"): h = base64.urlsafe_b64decode(v[2:] + "===").decode("utf-8", errors="ignore")
        except Exception: pass
      elif "/url?q=" in h:
        h = urllib.parse.unquote(h.split("/url?q=")[1].split("&")[0])
      if h.startswith("http"): raw.append(h)
    for m in self.rx_m.findall(txt):
      dm = m.lower().split("@")[-1]
      if dm not in D.FM: raw.append("https://" + dm)
    return self._flt(raw, k), len(raw)

  def _wext(self, k, urls, post_d=None):
    if time.time() < self.cd[k]: return [], 0
    out, rn = [], 0
    for u in urls:
      if self.stop_ev.is_set(): break
      try:
        if post_d:
          r = self.ss[k].post(u, data=post_d, headers=self._hdr(), proxies=self.tor_px, timeout=(5, 9))
        else:
          r = self.ss[k].get(u, headers=self._hdr(), proxies=self.tor_px, timeout=(5, 9))
        if r.status_code in (403, 429) or "sorry" in r.url or "captcha" in r.url:
          self._end(k, 0, True); return out, rn
        if r.status_code != 200: break
        b, n = self._ext_any(r.text, k)
        out.extend(b); rn += n
        if n == 0: break
      except Exception: break
      if len(urls) > 1: time.sleep(0.6)
    self._end(k, rn); return out, rn

  def c_osm(self, bb):
    q = f'[out:json][timeout:25];(nwr["craft"~"window_construction|carpenter|joiner|glaziery|builder|metal_construction|roofer|sun_protection"]({bb});nwr["shop"~"doors|window_blind|glaziery|building_materials|hardware|trade"]({bb});nwr["office"~"construction_company"]({bb});nwr["name"~"fenster|türen|haustür|bauelemente|rollladen|wintergarten|sonnenschutz|metallbau|tischlerei|schreinerei|bauunternehmen",i]({bb}););out tags;'
    for ep in ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter", "https://maps.mail.ru/osm/tools/overpass/api/interpreter"):
      if self.stop_ev.is_set(): break
      try:
        r = requests.post(ep, data={"data": q}, headers=self._hdr(), timeout=24)
        if r.status_code == 200:
          els = r.json().get("elements", []); raw = []
          for e in els:
            tg = e.get("tags", {})
            for wk in ("website", "contact:website", "url"):
              if tg.get(wk): raw.append(tg[wk])
            for ek in ("email", "contact:email"):
              em = (tg.get(ek) or "").lower()
              if "@" in em and em.split("@")[-1] not in D.FM: raw.append("https://" + em.split("@")[-1])
          return self._flt(raw, "OSM"), len(els)
      except Exception: continue
    return [], 0

  def _cerca(self, sex, sl, z, q, onda):
    q_de = f"{q} site:.de" if onda % 2 == 1 else f"{q} Deutschland"
    qq, qqd = urllib.parse.quote(q), urllib.parse.quote(q_de)
    cz, cs = urllib.parse.quote(z), urllib.parse.quote(sl)
    p0 = ((onda - 1) % 3) * 2
    jobs = [
      sex.submit(self._wext, "BING", [f"https://www.bing.com/search?q={qqd}&first={1+p*10}&setlang=de&cc=DE" for p in range(p0, p0 + 2)]),
      sex.submit(self._wext, "YAHOO", [f"https://de.search.yahoo.com/search?p={qqd}&b={1+p*10}" for p in range(p0, p0 + 2)]),
      sex.submit(self._wext, "DDG", ["https://html.duckduckgo.com/html/"], {"q": q_de, "kl": "de-de"}),
      sex.submit(self._wext, "BRAVE", [f"https://search.brave.com/search?q={qq}&country=de&search_lang=de"]),
      sex.submit(self._wext, "START", [f"https://www.startpage.com/sp/search?query={qqd}&language=deutsch"]),
      sex.submit(self._wext, "MOJEEK", [f"https://www.mojeek.com/search?q={qqd}&reg=de&lb=de"]),
      sex.submit(self._wext, "GS", [f"https://www.gelbeseiten.de/suche/{cs}/{cz}"]),
    ]
    cand, rt = [], 0
    for ft in as_completed(jobs):
      try: c, r = ft.result(); cand.extend(c); rt += r
      except Exception: pass
    return cand, rt

  def _get(self, u):
    s, hdr = self._ses(), self._hdr()
    for url, vf in ((u, True), (u, False), (("http://" + u[8:]) if u.startswith("https://") else "", False)):
      if not url: continue
      try:
        with s.get(url, headers=hdr, timeout=(4, 7), stream=True, verify=vf) as r:
          if r.status_code >= 400 or "html" not in r.headers.get("Content-Type", "html").lower(): continue
          b, n = [], 0
          for ch in r.iter_content(16384):
            b.append(ch); n += len(ch)
            if n >= 260000: break
          return r.url, b"".join(b).decode(r.encoding or "utf-8", errors="ignore")
      except Exception: pass
    return "", ""

  def _parse(self, r0, mails, tels, was, soc):
    rw = html.unescape(r0).replace("\\u0040", "@"); sp = BeautifulSoup(rw, "html.parser"); tx = sp.get_text(" ")
    mails.update(self.rx_m.findall(tx)); mails.update(self.rx_m.findall(rw.replace("%40", "@")))
    for hx in self.rx_cf.findall(r0):
      try:
        k = int(hx[:2], 16); m = "".join(chr(int(hx[i:i+2], 16) ^ k) for i in range(2, len(hx), 2))
        if self.rx_m.match(m): mails.add(m)
      except Exception: pass
    for u, d in self.rx_o.findall(tx): mails.add(f"{u}@{d}")
    for w in self.rx_wa.findall(rw): was.append(re.sub(r"\D", "", w))
    for pl, sl in self.rx_fb.findall(rw):
      if sl.lower() not in D.FB_B: soc.add(f"{'fb' if 'face' in pl.lower() else 'ig'}.com/{sl}")
    for a in sp.find_all("a", href=True):
      h = a["href"]
      if h.lower().startswith("mailto:"):
        m = urllib.parse.unquote(html.unescape(h[7:])).split("?")[0].strip()
        if self.rx_m.match(m): mails.add(m)
      elif h.lower().startswith("tel:"): tels.append(urllib.parse.unquote(h[4:]).strip())
    return sp, tx, rw

  def analizza(self, u, dom, src, zona, macro):
    if self.stop_ev.is_set(): return None
    ru, tx1 = self._get(u)
    if not tx1: return None
    self.db.dominio_nuovo(dom)
    mails, tlk, was, soc = set(), [], [], set()
    sp, txt, rwa = self._parse(tx1, mails, tlk, was, soc)
    og = sp.find("meta", {"property": "og:site_name"})
    ogn = og.get("content", "").strip() if og and og.get("content") else ""
    rt = (sp.title.string or "") if sp.title and sp.title.string else ""
    nome = (ogn if 2 < len(ogn) < 46 else re.split(r"[\|\-\u2013\u2014:]", re.sub(r"\s+", " ", rt).strip())[0].strip()[:46]) or dom

    # Obowiązkowe niemieckie Impressum + Kontakt + Über uns
    sub_kw = ("impressum", "kontakt", "ueber-uns", "über-uns", "unternehmen", "firma", "datenschutz", "agb", "standort")
    sub = [urljoin(ru, a["href"]) for a in sp.find_all("a", href=True) if any(k in urllib.parse.unquote(a["href"]).lower() for k in sub_kw) and self.host(urljoin(ru, a["href"])) == dom]
    defaults = [f"https://{dom}/impressum", f"https://{dom}/impressum/", f"https://{dom}/kontakt", f"https://{dom}/impressum.html"]
    for u2 in list(dict.fromkeys(sub + defaults))[:5]:
      if self.stop_ev.is_set(): break
      _, tx2 = self._get(u2)
      if tx2: _, t2, rw2 = self._parse(tx2, mails, tlk, was, soc); txt += " " + t2; rwa += " " + rw2

    tl = (nome + " " + txt).lower()
    if any(b in tl for b in D.NO_TXT): return None
    core_ok = any(k in tl for k in D.VC_CORE)
    vc_cnt = sum(1 for k in D.VC if k in tl)
    if not (core_ok or vc_cnt >= 2): return None

    pv, hrb, has_ust = self.estrai_fiscale_de(txt + " " + rwa, dom)
    if pv in self.db.bp: return None

    ok = [m.lower().strip() for m in mails if 5 < len(m) <= 54 and not re.match(r"^\d{4,}", m) and "www." not in m.lower() and not any(b in m.lower() for b in D.BAD_M) and not m.lower().endswith(D.SE) and m.lower().strip() not in self.db.bm]
    tels = [m.strip() for m in tlk + self.rx_tel.findall(txt) if 8 <= len(re.sub(r"\D", "", m)) <= 15]
    wa = next(("+" + w if not w.startswith("0") else "+49" + w[1:] for w in was if 9 <= len(w) <= 14), "")

    if ok:
      sr = sorted(set(ok), key=lambda m: (14 if dom in m else 0) + sum(len(D.PF_M) - i for i, p in enumerate(D.PF_M) if m.startswith(p)), reverse=True)
      m1, m2 = sr[0], (sr[1] if len(sr) > 1 else "")
    elif (tels or wa) and (has_ust or hrb):
      m1, m2 = f"formularz@{dom}", ""
    else:
      return None

    if not has_ust and not hrb and vc_cnt < 3:
      return None

    mc = self.rx_plz.search(txt); sede = ""
    if mc:
      cs = mc.group(2).strip(); sede = f"{mc.group(1)} {cs}"
      if len(cs) > 3 and len(self.extra_z) < 500:
        with self.lk: self.extra_z.append((cs, macro))
    msoc = self.rx_soc.search(txt)
    tp = re.sub(r"\s+", " ", msoc.group(0)).upper() if msoc else "FIRMA"
    tags = [n for n, ks in D.TG_M if any(k in tl for k in ks)] or ["Fenster & Türen"]
    bp, bt = [b for b in D.MP if b in tl], [b for b in D.MT if b in tl]
    br = bp + bt
    sh = any(x in tl for x in ("ausstellung", "showroom", "fachhandel", "bauelemente", "montage"))
    sc = min(100, (25 if has_ust else (17 if hrb else 10)) + (15 if not m1.startswith("formularz@") else 3) + (15 if tp != "FIRMA" else 5) + (22 if bp else (15 if bt else 5)) + (11 if sh else 0) + (6 if wa else 0) + (6 if dom in m1 else 0))
    pr = "1_TOP_GMBH_DE" if (has_ust and tp != "FIRMA" and not m1.startswith("formularz@")) else ("2_FACHHANDEL_MONTAGE" if (has_ust or sh) else "3_HANDWERK_B2B")
    return {"piva": pv, "dominio": dom, "azienda": nome, "tipo": tp, "score": sc, "priorita": pr, "fonte": src, "email": m1, "email2": m2, "hrb": hrb, "whatsapp": wa, "telefono": tels[0] if tels else "", "social": ", ".join(sorted(soc)[:2]), "citta": sede, "zona": zona, "macro": macro, "prodotti": ", ".join(tags), "marchi": ", ".join(br[:5]), "sito": u}

  def _proc(self, cand, zona, macro, wex):
    for i in range(0, len(cand), 45):
      if self.stop_ev.is_set(): break
      for ft in as_completed([wex.submit(self.analizza, u, d, sr, zona, macro) for u, d, sr in cand[i:i+45]]):
        if self.stop_ev.is_set(): break
        self.letti += 1
        try: res = ft.result()
        except Exception: continue
        if res and self.db.salva_azienda(res, self.sid):
          self.sal += 1; self.srl += (res["tipo"] != "FIRMA")
          with self.lk: self.leads.insert(0, res); del self.leads[15:]
          self.log(f"+ [{res['score']}] {res['azienda']} | {res['piva']} | {res['email']}")
      gc.collect()

  def _zone(self, onda):
    tz = [(z, m) for m, zs in D.ZONE_BASE for z in zs]
    if self.miasta_de:
      i0 = ((onda - 1) * 350) % max(1, len(self.miasta_de))
      tz.extend((x[0], x[1]) for x in self.miasta_de[i0:i0 + 400])
    with self.lk:
      if self.extra_z: tz.extend(self.extra_z); self.extra_z = []
    seen, out = set(), []
    for z, m in tz:
      if z.lower() not in seen: seen.add(z.lower()); out.append((z, m))
    random.shuffle(out)
    return out

  def _loop(self):
    sex, wex = ThreadPoolExecutor(max_workers=6), ThreadPoolExecutor(max_workers=8)
    tiles = list(D.OSM_TILES); random.shuffle(tiles)
    try:
      while not self.stop_ev.is_set():
        mod = D.MODS_ONDA[(self.onda - 1) % len(D.MODS_ONDA)]
        tz = self._zone(self.onda)
        chs = list(D.CH); random.shuffle(chs)
        fatti = 0
        self.log(f"-> FALA #{self.onda} START: {len(tz)} miast w 16 landach Niemiec")

        for t_idx in range(3):
          if self.stop_ev.is_set(): break
          nq, om, bb = tiles[(self.onda * 3 + t_idx) % len(tiles)]
          qo = f"osmde|{nq}"
          if qo not in self.db.qok:
            self.query, self.stato = f"Mapa B2B {nq} ({om})", f"Skanowanie mapy {nq}..."
            oc, orn = self.c_osm(bb)
            if orn > 0: self.db.segna_query(qo)
            self.log(f"Mapa {nq}: {len(oc)} niemieckich firm do analizy")
            if oc: self._proc(oc, nq, om, wex)

        for ic, kp in enumerate(chs):
          if self.stop_ev.is_set(): break
          if ic > 0 and ic % 3 == 0:
            nq, om, bb = tiles[(ic + self.onda) % len(tiles)]; qo = f"osmde|{nq}"
            if qo not in self.db.qok:
              self.query, self.stato = f"Mapa B2B {nq} ({om})", f"Mapa {nq}..."
              oc, orn = self.c_osm(bb)
              if orn > 0: self.db.segna_query(qo)
              if oc: self.log(f"Mapa {nq}: {len(oc)} nowych stron"); self._proc(oc, nq, om, wex)

          sl, ph = kp.split(":", 1)
          for z, macro in tz:
            if self.stop_ev.is_set(): break
            ql = f"dev1|{self.onda}|{sl}|{z}".lower()
            if ql in self.db.qok: continue
            fatti += 1
            q = f"{ph}{mod} {z}".strip()
            self.query, self.stato = f"[Fala {self.onda}] {q}", f"Niemcy: {z} ({macro})"
            cand, rt = self._cerca(sex, sl, z, q, self.onda)
            if rt > 0: self.db.segna_query(ql)
            if cand: self._proc(cand, z, macro, wex)
        self.onda += 1
        if fatti == 0 and self.onda > 60: self.onda = 1; time.sleep(2)
    except Exception as e:
      self.log(f"BŁĄD SILNIKA: {e}"); self.stato = f"Błąd: {e}"
    finally:
      sex.shutdown(wait=False, cancel_futures=True); wex.shutdown(wait=False, cancel_futures=True); self.running = False

ENGINE = None
def init_engine(base_dir):
  global ENGINE
  if ENGINE is None: ENGINE = EkoEngine(base_dir)

def start_search():
  if ENGINE and not ENGINE.running:
    ENGINE.stop_ev.clear(); ENGINE.running = True
    ENGINE.sid, ENGINE.inizio = time.strftime("%d-%m_%H-%M-%S"), time.strftime("%d/%m/%Y %H:%M")
    ENGINE.sal = ENGINE.srl = ENGINE.letti = 0; ENGINE.docx, ENGINE.leads = "", []
    ENGINE.stato = f"Fala {ENGINE.onda} uruchomiona..."; ENGINE.log(f"=== START NIEMCY 16 LANDÓW {ENGINE.sid} ===")
    threading.Thread(target=ENGINE._loop, daemon=True).start()

def manual_unblock_ip():
  if ENGINE: ENGINE.sblocca_ip("Ręczny reset")

def stop_and_build_docx():
  if not ENGINE: return ""
  ENGINE.stop_ev.set(); ENGINE.stato = "Tworzenie raportu Word DOCX..."
  for _ in range(12):
    if not ENGINE.running: break
    time.sleep(0.25)
  ENGINE.running = False
  return crea_report_docx_csv(ENGINE.db, ENGINE.sid or time.strftime("%d-%m_%H-%M"), {"inizio": ENGINE.inizio, "letti": ENGINE.letti, "rot": ENGINE.rot})

def set_docx_ready(fn):
  if ENGINE: ENGINE.docx, ENGINE.stato = fn, f"Zapisano w Pobrane: {fn}"; ENGINE.log(f"GOTOWY DOCX: {fn}")

def get_status_json():
  if not ENGINE: return "{}"
  az, dm = ENGINE.db.conta_storico()
  act = sum(1 for k in D.ENG if time.time() >= ENGINE.cd[k])
  return json.dumps({"running": ENGINE.running, "stato": ENGINE.stato, "ip": ENGINE.ip, "modo": ENGINE.modo, "rot": ENGINE.rot, "pxn": act, "sal": ENGINE.sal, "srl": ENGINE.srl, "letti": ENGINE.letti, "query": ENGINE.query, "tot_az": az, "tot_dom": dm, "docx": ENGINE.docx, "leads": ENGINE.leads, "logs": ENGINE.logs})
