def _s(x): return tuple(i.strip() for i in x.split("|") if i.strip())

ENG = ("OSM", "BING", "YAHOO", "DDG", "BRAVE", "START", "MOJEEK", "GS")
CITIES_URLS = (
  "https://raw.githubusercontent.com/pensnarik/german-cities/master/germany.json",
  "https://raw.githubusercontent.com/zauberware/german-cities/master/cities.json",
)

FM = set(_s("gmail.com|googlemail.com|gmx.de|gmx.net|web.de|t-online.de|freenet.de|arcor.de|hotmail.de|hotmail.com|outlook.de|outlook.com|yahoo.de|yahoo.com|icloud.com|vodafone.de|1und1.de|kabelmail.de|posteo.de|mail.de"))
SD = _s("facebook|instagram|linkedin|xing.com|youtube|tiktok|pinterest|x.com|twitter|gelbeseiten.de|dasoertliche.de|11880.com|meinestadt.de|golocal.de|cylex.de|branchenbuch|firmenwissen.de|northdata.de|unternehmensregister.de|handelsregister.de|bundesanzeiger.de|creditreform|wlw.de|wer-liefert-was|kompass|europages|trustpilot|provenexpert|myhammer.de|check24.de|aroundhome.de|käuferportal|kleinanzeigen.de|ebay|amazon|obi.de|bauhaus.info|hornbach.de|toom.de|hagebau.de|globus-baumarkt|hellweg.de|roller.de|poco.de|ikea|manomano|google|bing|microsoft|yahoo|duckduckgo|brave.com|mojeek.com|startpage.com|qwant.com|ecosia.org|wikipedia|wikimedia|openstreetmap|immobilienscout24|immowelt|immonet|spiegel.de|bild.de|zeit.de|faz.net|sueddeutsche|welt.de|focus.de|chip.de|heise.de|ekookna|eko-okna|carglass|schueco.com|schuco.com|rehau.com|veka.de|aluplast.de|gealan.de|salamander-windows|profine-group|kommerling|koemmerling|trocal|internorm.com|finstral.com|drutex|oknoplast|qfort|velux.de|roto-frank|siegenia|gu-gruppe|winkhaus|hoermann.de|hormann|warema.de|roma.de|somfy.de|weinor.de|solarlux.de|heroal.de|stepstone.de|indeed|arbeitsagentur.de|kununu|whatsapp|wixsite|jimdosite|wordpress.com|wordpress.org|blogspot.|bund.de|nrw.de|bayern.de|schluesseldienst|rohrreinigung")
SE = _s(".pl|.it|.fr|.es|.uk|.us|.ca|.au|.nl|.cn|.ru|.gov|.edu|.pdf|.jpg|.jpeg|.png|.gif|.webp|.css|.js|.svg|.zip|.woff2|.wixpress.com")
NO_TXT = _s("schlüsseldienst 24|türöffnung zum festpreis|notdienst türöffnung|autoglas|scheibenwechsel pkw|windschutzscheibe|gebäudereinigung|bestattungen|immobilienmakler")

VC_CORE = _s("fensterbau|fensterbauer|kunststofffenster|alufenster|aluminiumfenster|holz-alu-fenster|fenster und türen|fenster & türen|haustüren|bauelemente|fenstermontage|fensterhandel|rollladenbau|rollladen und sonnenschutz|wintergartenbau|terrassenüberdachung|tischlerei|schreinerei|metallbau")
VC = _s("fenster|türen|haustür|haustüren|kunststofffenster|pvc|aluminium|holzfenster|schiebetür|hebeschiebetür|hst|psk|rollladen|rollläden|raffstore|raffstoren|jalousie|sonnenschutz|insektenschutz|fliegengitter|garagentor|sektionaltor|terrassendach|terrassenüberdachung|pergola|wintergarten|vordach|markise|markisen|bauelemente|montage|fenstermontage|einbau|sanierung|altbausanierung|renovierung|bauunternehmen|baufirma|hochbau|schlüsselfertig|glaserei|metallbau|schreinerei|tischlerei|ausstellung|fachhandel")

MP = _s("aluplast|salamander|veka|rehau|kömmerling|kommerling|gealan|deceuninck|schüco|schueco|trocal|internorm|oknoplast|drutex|qfort|aliplast|reynaers|heroal|wicona")
MT = _s("finstral|weru|gayko|hilzinger|pauly|kneer|südfenster| TMP |unilux|höhBAU|hörmann|hormann|novoferm|teckentrup|roma|warema|somfy|weinor|solarlux|markilux|erfal|ehret|velux|roto|winkhaus|siegenia|maco|wisniowski")
BAD_M = _s("example.|domain.com|ihredomain|musterfirma|sentry|noreply|no-reply|wordpress|cloudflare|datenschutz@|dpo@|privacy@|wix.com|ionos.|strato.")
PF_M = _s("einkauf@|angebot@|anfrage@|vertrieb@|verkauf@|kalkulation@|auftragsbearbeitung@|geschaeftsfuehrung@|info@|kontakt@|mail@|buero@|service@")

TG_M = (
  ("Okna PVC", ("kunststofffenster", "pvc-fenster", "pvc fenster", "kunststoff-fenster")),
  ("Aluminium", ("aluminiumfenster", "alufenster", "metallbau", "hebeschiebetür", "aluminium")),
  ("Drzwi / Bramy", ("haustür", "haustüren", "innentüren", "garagentor", "sektionaltor")),
  ("Montaż / Bauelemente", ("bauelemente", "fenstermontage", "montagebetrieb", "fachhandel", "ausstellung")),
  ("Firma budowlana", ("bauunternehmen", "baufirma", "sanierung", "altbausanierung", "hochbau", "generalunternehmer")),
  ("Rolety / Pergole", ("rollladen", "rollläden", "raffstore", "sonnenschutz", "terrassenüberdachung", "pergola", "wintergarten")),
)
FB_B = set(_s("sharer|share|plugins|dialog|tr|intent|events|groups|watch|reel|p|explore|privacy|policies|login|help"))
UAS = (
  "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36",
  "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_4) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15",
  "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:134.0) Gecko/20100101 Firefox/134.0",
)

CH = list(_s(
  "fensterbau:fensterbau kunststofffenster|fenster:fenster und türen fachhandel|"
  "kunststofffenster:kunststofffenster montage verkauf|bauelemente:bauelemente fenster haustüren|"
  "haustueren:haustüren fenster ausstellung|alufenster:aluminiumfenster metallbau fenster|"
  "fenstermontage:fenstermontage bauelemente montagebetrieb|rollladen:rollladen sonnenschutz fenster|"
  "raffstore:raffstoren rollläden fensterbau|terrassendach:terrassenüberdachung pergola wintergarten|"
  "wintergarten:wintergartenbau aluminium glas|garagentore:garagentore sektionaltore haustüren|"
  "tischlerei:tischlerei fenster türen montage|schreinerei:schreinerei fensterbau haustüren|"
  "glaserei:glaserei fensterbau schiebetüren|metallbau:metallbau fenster fassaden türen|"
  "altbausanierung:altbausanierung fenstertausch bauunternehmen|bauunternehmen:bauunternehmen schlüsselfertig sanierung|"
  "baustoffhandel:baustoffhandel bauelemente fenster türen|sonnenschutz:markisen pergolen sonnenschutztechnik|"
  "fensterhandel:fensterhandel pvc alu fenster|schiebetueren:hebeschiebetüren fenster ausstellung|"
  "systeme-pvc:fensterbau veka rehau aluplast|systeme-alu:fensterbau schüco salamander gealan"
))

MODS_ONDA = ("", " gmbh", " ausstellung", " montage", " fachhandel", " bau", " anfrage", " meisterbetrieb", " kg", " sanierung")

# Wszystkie 16 Bundesländer Niemiec (pełne pokrycie kraju)
ZONE_BASE = [
  ("NRW (Nadrenia Płn.-Westfalia)", _s("Köln|Düsseldorf|Dortmund|Essen|Duisburg|Bochum|Wuppertal|Bielefeld|Bonn|Münster|Mönchengladbach|Gelsenkirchen|Aachen|Krefeld|Oberhausen|Hagen|Hamm|Mülheim an der Ruhr|Leverkusen|Solingen|Herne|Neuss|Paderborn|Bottrop|Recklinghausen|Bergisch Gladbach|Remscheid|Moers|Siegen|Gütersloh|Witten|Iserlohn|Düren|Ratingen|Lünen|Marl|Velbert|Minden|Rheine|Troisdorf|Detmold|Arnsberg|Castrop-Rauxel|Lüdenscheid| Bocholt|Lippstadt|Dinslaken| Kerpen|Unna|Dormagen|Grevenbroich|Herten|Bergheim|Wesel|Langenfeld|Euskirchen|Stolberg|Kleve|Soest|Menden")),
  ("Bayern (Bawaria)", _s("München|Nürnberg|Augsburg|Regensburg|Ingolstadt|Würzburg|Fürth|Erlangen|Bamberg|Bayreuth|Landshut|Aschaffenburg|Kempten|Rosenheim|Neu-Ulm|Schweinfurt|Passau|Freising|Straubing|Dachau|Hof|Kaufbeuren|Memmingen|Weiden|Amberg|Ansbach|Coburg|Schwabach|Germering|Neumarkt|Fürstenfeldbruck|Erding|Deggendorf|Forchheim|Friedberg|Neuburg|Landsberg am Lech|Schwandorf|Königsbrunn|Kulmbach|Garmisch-Partenkirchen|Traunstein|Dingolfing")),
  ("Baden-Württemberg", _s("Stuttgart|Karlsruhe|Mannheim|Freiburg im Breisgau|Heidelberg|Ulm|Heilbronn|Pforzheim|Reutlingen|Esslingen|Ludwigsburg|Tübingen|Villingen-Schwenningen|Konstanz|Aalen|Sindelfingen|Schwäbisch Gmünd|Friedrichshafen|Offenburg|Göppingen|Waiblingen|Baden-Baden|Ravensburg|Lörrach|Heidenheim|Rastatt|Böblingen|Singen|Leonberg|Albstadt|Fellbach|Lahr|Bruchsal|Rottenburg|Bietigheim-Bissingen|Nürtingen|Kirchheim unter Teck|Schorndorf|Ettlingen|Backnang|Tuttlingen|Balingen|Crailsheim")),
  ("Niedersachsen & Bremen", _s("Hannover|Bremen|Braunschweig|Oldenburg|Osnabrück|Wolfsburg|Göttingen|Salzgitter|Hildesheim|Delmenhorst|Wilhelmshaven|Lüneburg|Celle|Garbsen|Hameln|Lingen|Langenhagen|Nordhorn|Wolfenbüttel|Goslar|Peine|Cuxhaven|Emden|Stade|Melle|Neustadt am Rübenberge|Lehrte|Seevetal|Gifhorn|Wunstorf|Aurich|Leer|Vechta|Buxtehude|Buchholz|Papenburg|Meppen|Cloppenburg|Bremerhaven")),
  ("Hessen (Hesja)", _s("Frankfurt am Main|Wiesbaden|Kassel|Darmstadt|Offenbach am Main|Hanau|Gießen|Marburg|Fulda|Rüsselsheim|Bad Homburg|Wetzlar|Oberursel|Rodgau|Dreieich|Bensheim|Hofheim|Maintal|Neu-Isenburg|Langen|Limburg an der Lahn|Mörfelden-Walldorf|Viernheim|Dietzenbach|Bad Vilbel|Lampertheim|Bad Nauheim|Friedberg|Taunusstein|Kelkheim|hattersheim|Heppenheim|Butzbach| Eschwege")),
  ("Berlin & Brandenburg", _s("Berlin|Potsdam|Cottbus|Brandenburg an der Havel|Frankfurt (Oder)|Oranienburg|Falkensee|Eberswalde|Bernau bei Berlin|Königs Wusterhausen|Fürstenwalde|Neuruppin|Schwedt|Blankenfelde-Mahlow|Strausberg|Hennigsdorf|Werder|Teltow|Wandlitz|Ludwigsfelde|Senftenberg|Rathenow|Spremberg|Luckenwalde|Prenzlau")),
  ("Sachsen & Thüringen", _s("Leipzig|Dresden|Chemnitz|Zwickau|Plauen|Görlitz|Freiberg|Bautzen|Freital|Pirna|Riesa|Radebeul|Meißen|Zittau|Delitzsch|Limbach-Oberfrohna|Markkleeberg|Glauchau|Erfurt|Jena|Gera|Weimar|Gotha|Nordhausen|Eisenach|Suhl|Mühlhausen|Altenburg|Ilmenau|Saalfeld|Arnstadt|Rudolstadt")),
  ("Rheinland-Pfalz & Saarland", _s("Mainz|Ludwigshafen am Rhein|Koblenz|Trier|Kaiserslautern|Worms|Neuwied|Neustadt an der Weinstraße|Bad Kreuznach|Speyer|Frankenthal|Landau in der Pfalz|Pirmasens|Zweibrücken|Idar-Oberstein|Andernach|Bad Neuenahr-Ahrweiler|Bingen|Ingelheim|Germersheim|Wittlich|Saarbrücken|Neunkirchen|Homburg|Völklingen|Sankt Ingbert|Saarlouis|Merzig|Sankt Wendel")),
  ("Schleswig-Holstein & Hamburg", _s("Hamburg|Kiel|Lübeck|Flensburg|Neumünster|Norderstedt|Elmshorn|Pinneberg|Wedel|Ahrensburg|Geesthacht|Itzehoe|Rendsburg|Henstedt-Ulzburg|Reinbek|Bad Oldesloe|Schleswig|Husum|Eckernförde|Heide|Quickborn|Kaltenkirchen|Bad Schwartau|Eutin")),
  ("Sachsen-Anhalt & Mecklenburg-Vorp.", _s("Magdeburg|Halle (Saale)|Dessau-Roßlau|Wittenberg|Weißenfels|Halberstadt|Stendal|Bitterfeld-Wolfen|Merseburg|Wernigerode|bernburg|Naumburg|Sangerhausen|Aschersleben|Quedlinburg|Staßfurt|Rostock|Schwerin|Neubrandenburg|Stralsund|Greifswald|Wismar|Güstrow|Waren|Neustrelitz")),
]

# 24 szybkie kafelki OSM pokrywające całe Niemcy od granicy z Danią po Alpy i od NRW po granicę z Polską
OSM_TILES = [
  ("DE_Berlin_Brand", "Berlin & Brandenburg", "52.2,12.8,52.8,13.9"),
  ("DE_Hamburg_SH", "Schleswig-Holstein & Hamburg", "53.3,9.6,54.0,10.5"),
  ("DE_Kiel_Luebeck", "Schleswig-Holstein & Hamburg", "53.8,10.0,54.5,11.0"),
  ("DE_Ruhr_West", "NRW (Nadrenia Płn.-Westfalia)", "51.3,6.6,51.7,7.3"),
  ("DE_Ruhr_Ost_DO", "NRW (Nadrenia Płn.-Westfalia)", "51.3,7.3,51.7,8.0"),
  ("DE_Koeln_Bonn", "NRW (Nadrenia Płn.-Westfalia)", "50.6,6.7,51.2,7.3"),
  ("DE_Duesseldorf_MG", "NRW (Nadrenia Płn.-Westfalia)", "51.0,6.1,51.4,6.9"),
  ("DE_Muenster_OWL", "NRW (Nadrenia Płn.-Westfalia)", "51.7,7.4,52.2,8.7"),
  ("DE_Hannover_BS", "Niedersachsen & Bremen", "52.1,9.5,52.6,10.7"),
  ("DE_Bremen_Oldenb", "Niedersachsen & Bremen", "52.9,8.1,53.3,9.0"),
  ("DE_Osnabrueck_Ems", "Niedersachsen & Bremen", "52.1,7.2,52.6,8.3"),
  ("DE_Frankfurt_Rhein", "Hessen (Hesja)", "49.8,8.2,50.3,9.1"),
  ("DE_Kassel_Mitte", "Hessen (Hesja)", "50.8,9.1,51.4,9.8"),
  ("DE_Mainz_Pfalz", "Rheinland-Pfalz & Saarland", "49.3,7.7,50.0,8.5"),
  ("DE_Saar_Trier", "Rheinland-Pfalz & Saarland", "49.1,6.5,49.8,7.3"),
  ("DE_Stuttgart_Neckar", "Baden-Württemberg", "48.6,8.9,49.2,9.6"),
  ("DE_Karlsruhe_Mannh", "Baden-Württemberg", "48.9,8.2,49.6,8.8"),
  ("DE_Freiburg_Bodensee", "Baden-Württemberg", "47.6,7.6,48.2,9.5"),
  ("DE_Muenchen_Oberbay", "Bayern (Bawaria)", "47.9,11.2,48.4,12.0"),
  ("DE_Augsburg_Ulm", "Bayern (Bawaria)", "48.2,9.9,48.6,11.0"),
  ("DE_Nuernberg_Franken", "Bayern (Bawaria)", "49.3,10.7,49.8,11.4"),
  ("DE_Regensb_Niederbay", "Bayern (Bawaria)", "48.5,12.0,49.1,13.5"),
  ("DE_Leipzig_Halle", "Sachsen & Thüringen", "51.2,11.8,51.6,12.6"),
  ("DE_Dresden_Sachsen", "Sachsen & Thüringen", "50.8,12.8,51.2,14.1"),
]
