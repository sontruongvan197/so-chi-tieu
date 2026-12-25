package vn.sochitieu.app;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.*;
import java.io.*;
import java.util.Collections;

/** Mở giao diện web đóng gói trong assets. Mọi yêu cầu ra mạng đều bị chặn. */
public class MainActivity extends Activity {
    // Tên miền Google dành riêng cho nội dung nằm trong app, không có máy chủ thật.
    static final String HOST = "appassets.androidplatform.net";
    static final int SAVE = 1, PICK = 2;
    WebView web;
    String pending;
    ValueCallback<Uri[]> picker;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        web = new WebView(this);
        web.setBackgroundColor(getResources().getColor(R.color.bg));
        setContentView(web);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(true); // đọc tệp người dùng chọn khi nhập
        web.addJavascriptInterface(new Bridge(), "Native");
        web.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
                Uri u = r.getUrl();
                String scheme = u.getScheme();
                if ("blob".equals(scheme) || "data".equals(scheme)) return null;
                String p = u.getPath();
                if ("https".equals(scheme) && HOST.equals(u.getHost()) && p != null && !p.contains("..")) {
                    p = p.equals("/") ? "index.html" : p.substring(1);
                    try { return new WebResourceResponse(mime(p), "utf-8", getAssets().open("www/" + p)); }
                    catch (IOException e) { /* rơi xuống 404 */ }
                }
                return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found",
                    Collections.<String, String>emptyMap(), new ByteArrayInputStream(new byte[0]));
            }
            @Override public boolean shouldOverrideUrlLoading(WebView v, String url) {
                return !HOST.equals(Uri.parse(url).getHost());
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (picker != null) picker.onReceiveValue(null);
                picker = cb;
                Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*");
                try { startActivityForResult(i, PICK); }
                catch (ActivityNotFoundException e) { picker = null; cb.onReceiveValue(null); }
                return true;
            }
        });
        web.loadUrl("https://" + HOST + "/");
    }

    static String mime(String p) {
        return p.endsWith(".html") ? "text/html" : p.endsWith(".js") ? "text/javascript"
            : p.endsWith(".woff2") ? "font/woff2" : p.endsWith(".png") ? "image/png" : p.endsWith(".jpg") ? "image/jpeg" : "application/octet-stream";
    }

    class Bridge {
        @JavascriptInterface public void save(final String name, final String type, final String data) {
            runOnUiThread(new Runnable() { public void run() {
                pending = data;
                Intent i = new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                    .setType(type).putExtra(Intent.EXTRA_TITLE, name);
                try { startActivityForResult(i, SAVE); }
                catch (ActivityNotFoundException e) { saved(false); }
            } });
        }
    }

    void saved(boolean ok) {
        pending = null;
        web.evaluateJavascript("window.nativeSaved&&nativeSaved(" + ok + ")", null);
    }

    @Override protected void onActivityResult(int code, int result, Intent d) {
        Uri u = result == RESULT_OK && d != null ? d.getData() : null;
        if (code == PICK && picker != null) {
            picker.onReceiveValue(u == null ? null : new Uri[]{u});
            picker = null;
        } else if (code == SAVE) {
            boolean ok = false;
            if (u != null && pending != null) {
                try (OutputStream o = getContentResolver().openOutputStream(u, "wt")) {
                    o.write(pending.getBytes("UTF-8"));
                    ok = true;
                } catch (Exception e) { ok = false; }
            }
            saved(ok);
        }
    }

    @Override public void onBackPressed() {
        web.evaluateJavascript("!!(window.nativeBack&&nativeBack())", new ValueCallback<String>() {
            public void onReceiveValue(String closed) { if (!"true".equals(closed)) moveTaskToBack(true); }
        });
    }

    @Override protected void onDestroy() { web.destroy(); super.onDestroy(); }
}
