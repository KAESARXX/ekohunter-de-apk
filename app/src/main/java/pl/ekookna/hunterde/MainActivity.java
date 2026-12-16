package pl.ekookna.hunterde;

import android.app.Activity;
import android.content.ContentResolver;
import android.content.ContentValues;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.provider.MediaStore;
import android.webkit.JavascriptInterface;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;
import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;

public class MainActivity extends Activity {
    private WebView webView;
    private Uri lastDocxUri = null;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (!Python.isStarted()) {
            Python.start(new AndroidPlatform(getApplicationContext()));
        }
        Python.getInstance().getModule("hunter")
              .callAttr("init_engine", getFilesDir().getAbsolutePath());

        if (Build.VERSION.SDK_INT >= 33) {
            requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"}, 103);
        }

        webView = new WebView(this);
        WebSettings ws = webView.getSettings();
        ws.setJavaScriptEnabled(true);
        ws.setDomStorageEnabled(true);
        webView.setWebViewClient(new WebViewClient());
        webView.addJavascriptInterface(new Bridge(), "Android");
        setContentView(webView);
        webView.loadDataWithBaseURL("https://ekohunterde.local/", UI_HTML, "text/html", "UTF-8", null);
    }

    private Uri exportToDownloads(File src, String mime) {
        try {
            if (!src.exists()) return null;
            if (Build.VERSION.SDK_INT >= 29) {
                ContentValues cv = new ContentValues();
                cv.put(MediaStore.MediaColumns.DISPLAY_NAME, src.getName());
                cv.put(MediaStore.MediaColumns.MIME_TYPE, mime);
                cv.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS);
                ContentResolver cr = getContentResolver();
                Uri uri = cr.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, cv);
                if (uri != null) {
                    try (InputStream in = new FileInputStream(src);
                         OutputStream out = cr.openOutputStream(uri)) {
                        byte[] buf = new byte[16384];
                        int n;
                        while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
                    }
                }
                return uri;
            } else {
                File dir = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS);
                if (!dir.exists()) dir.mkdirs();
                File dst = new File(dir, src.getName());
                try (InputStream in = new FileInputStream(src);
                     OutputStream out = new FileOutputStream(dst)) {
                    byte[] buf = new byte[16384];
                    int n;
                    while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
                }
                return Uri.fromFile(dst);
            }
        } catch (Exception e) {
            return null;
        }
    }

    public class Bridge {
        @JavascriptInterface
        public String status() {
            return Python.getInstance().getModule("hunter")
                         .callAttr("get_status_json").toString();
        }

        @JavascriptInterface
        public void start() {
            Intent i = new Intent(MainActivity.this, HunterService.class);
            startForegroundService(i);
        }

        @JavascriptInterface
        public void unblockIp() {
            new Thread(() -> Python.getInstance().getModule("hunter")
                                   .callAttr("manual_unblock_ip")).start();
        }

        @JavascriptInterface
        public void stopDocx() {
            new Thread(() -> {
                String res = Python.getInstance().getModule("hunter")
                                   .callAttr("stop_and_build_docx").toString();
                stopService(new Intent(MainActivity.this, HunterService.class));
                String[] parts = res.split("\\|");
                File fDocx = new File(parts[0]);
                Uri uDoc = exportToDownloads(fDocx, "application/vnd.openxmlformats-officedocument.wordprocessingml.document");
                if (parts.length > 1) {
                    exportToDownloads(new File(parts[1]), "text/csv");
                }
                lastDocxUri = uDoc;
                Python.getInstance().getModule("hunter")
                      .callAttr("set_docx_ready", fDocx.getName());
                runOnUiThread(() -> Toast.makeText(MainActivity.this,
                    "Zapisano w Pobrane (Download): " + fDocx.getName(), Toast.LENGTH_LONG).show());
            }).start();
        }

        @JavascriptInterface
        public void openDocx() {
            runOnUiThread(() -> {
                if (lastDocxUri == null) {
                    Toast.makeText(MainActivity.this, "Plik zapisany w folderze Pobrane (Download)", Toast.LENGTH_SHORT).show();
                    return;
                }
                try {
                    Intent v = new Intent(Intent.ACTION_VIEW);
                    v.setDataAndType(lastDocxUri, "application/vnd.openxmlformats-officedocument.wordprocessingml.document");
                    v.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                    startActivity(Intent.createChooser(v, "Otwórz Raport DOCX"));
                } catch (Throwable e) {
                    Toast.makeText(MainActivity.this, "Otwórz folder Pobrane (Download) w telefonie", Toast.LENGTH_LONG).show();
                }
            });
        }
    }

    private static final String UI_HTML = """
<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<style>
*{box-sizing:border-box;font-family:system-ui,-apple-system,sans-serif}
body{margin:0;background:#111827;color:#f8fafc;padding:14px;padding-bottom:36px}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}
.ttl{font-size:19px;font-weight:800;color:#fbbf24}
.bdg{padding:5px 11px;border-radius:20px;font-size:12px;font-weight:700}
.on{background:#065f46;color:#6ee7b7}.off{background:#374151;color:#cbd5e1}
.card{background:#1f2937;border:1px solid #374151;border-radius:14px;padding:13px;margin-bottom:12px}
.row{display:flex;justify-content:space-between;align-items:center;font-size:13px}
.ip{font-weight:700;color:#fde68a;font-family:monospace;font-size:14px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:12px}
.st{background:#1f2937;border:1px solid #374151;border-radius:12px;padding:11px;text-align:center}
.nm{font-size:24px;font-weight:800;color:#60a5fa}.g{color:#34d399}.y{color:#fbbf24}
.lb{font-size:11px;color:#9ca3af;margin-top:3px;text-transform:uppercase}
.btns{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:12px}
button{border:none;border-radius:12px;padding:15px 10px;font-size:13px;font-weight:800;color:#fff}
button:active{transform:scale(0.97);opacity:0.9}
.b1{background:linear-gradient(135deg,#059669,#10b981)}
.b2{background:linear-gradient(135deg,#dc2626,#ef4444)}
.b3{background:linear-gradient(135deg,#d97706,#f59e0b);grid-column:span 2;padding:13px;color:#111827}
.b4{background:linear-gradient(135deg,#2563eb,#3b82f6);width:100%;margin-bottom:12px;display:none}
.ld{border-bottom:1px solid #374151;padding:8px 0;font-size:13px}
.ld:last-child{border:none}
.log{font-family:monospace;font-size:11px;color:#9ca3af;max-height:155px;overflow-y:auto;line-height:1.5}
</style></head><body>
<div class="top"><div class="ttl">EkoHunter NIEMCY (DE)</div><div id="bdg" class="bdg off">ZATRZYMANO</div></div>
<div class="card">
  <div class="row">
    <div>Silnik: <b id="modo">Start...</b><br><span style="color:#9ca3af;font-size:11px">Resety IP: <b id="rot">0</b> | Aktywne źródła: <b id="pxn">8</b>/8</span></div>
    <div style="text-align:right">Twój IP:<br><span id="ip" class="ip">...</span></div>
  </div>
  <div id="stato" style="font-size:13px;color:#e5e7eb;margin-top:8px">Gotowy (16 landów Niemiec)</div>
  <div id="qatt" style="font-size:11px;color:#9ca3af;margin-top:4px">-</div>
</div>
<button id="dlbtn" class="b4" onclick="Android.openDocx()">OTWÓRZ RAPORT DOCX</button>
<div class="btns">
  <button class="b1" onclick="Android.start()">URUCHOM SZUKANIE</button>
  <button class="b2" onclick="ferma()">STOP I UTWÓRZ DOCX</button>
  <button class="b3" onclick="sblocca()">ODBLOKUJ / ZMIEŃ IP TERAZ</button>
</div>
<div class="grid">
  <div class="st"><div id="s1" class="nm g">0</div><div class="lb">Klienci w sesji</div></div>
  <div class="st"><div id="s2" class="nm y">0</div><div class="lb">Spółki GmbH / KG / AG</div></div>
  <div class="st"><div id="s3" class="nm">0</div><div class="lb">Cała baza Niemcy</div></div>
  <div class="st"><div id="s4" class="nm">0</div><div class="lb">Zapamiętane strony</div></div>
</div>
<div class="card">
  <div style="font-weight:700;margin-bottom:6px;font-size:14px">Ostatnio znalezieni klienci (Całe Niemcy)</div>
  <div id="leads"><div style="color:#6b7280;font-size:12px">Kliknij URUCHOM SZUKANIE, aby rozpocząć...</div></div>
</div>
<div class="card">
  <div style="font-weight:700;margin-bottom:6px;font-size:13px">Dziennik pracy na żywo (DE)</div>
  <div id="logs" class="log"></div>
</div>
<script>
function ferma(){document.getElementById('stato').innerText='Tworzenie raportu Word DOCX w Pobrane...';Android.stopDocx();}
function sblocca(){document.getElementById('stato').innerText='Resetowanie sesji i odblokowywanie IP...';Android.unblockIp();}
function tick(){
  try{
    let d=JSON.parse(Android.status());
    let b=document.getElementById('bdg');
    b.innerText=d.running?'SZUKANIE...':'ZATRZYMANO';
    b.className='bdg '+(d.running?'on':'off');
    document.getElementById('modo').innerText=d.modo;
    document.getElementById('ip').innerText=d.ip;
    document.getElementById('rot').innerText=d.rot;
    document.getElementById('pxn').innerText=d.pxn;
    document.getElementById('stato').innerText=d.stato+' (Sprawdzone strony: '+d.letti+')';
    document.getElementById('qatt').innerText='Cel: '+d.query;
    document.getElementById('s1').innerText=d.sal;
    document.getElementById('s2').innerText=d.srl;
    document.getElementById('s3').innerText=d.tot_az;
    document.getElementById('s4').innerText=d.tot_dom;
    let dl=document.getElementById('dlbtn');
    if(d.docx){dl.style.display='block';dl.innerText='OTWÓRZ DOCX: '+d.docx;}
    if(d.leads&&d.leads.length){
      document.getElementById('leads').innerHTML=d.leads.map(x=>
        '<div class="ld"><b style="color:#fbbf24">['+x.score+'] '+x.azienda+' ('+x.tipo+')</b><br>'+
        x.email+(x.whatsapp?' | WA: '+x.whatsapp:(x.telefono?' | Tel: '+x.telefono:''))+'<br>'+
        '<span style="color:#9ca3af;font-size:11px">'+x.piva+' | '+(x.citta||x.zona)+' ['+x.macro+'] | '+x.prodotti+'</span></div>'
      ).join('');
    }
    document.getElementById('logs').innerHTML=(d.logs||[]).join('<br>');
  }catch(e){}
}
setInterval(tick,1800);tick();
</script></body></html>
""";
}
