package com.manisoft.lumina;

import android.app.Activity;
import android.app.AlertDialog;
import android.app.DownloadManager;
import android.content.ContentValues;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.NetworkInfo;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.os.Handler;
import android.os.Looper;
import android.print.PrintAttributes;
import android.print.PrintDocumentAdapter;
import android.print.PrintManager;
import android.provider.MediaStore;
import android.util.Base64;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.webkit.CookieManager;
import android.webkit.DownloadListener;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.TextView;
import android.widget.Toast;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.File;
import java.io.FileOutputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;

public class MainActivity extends Activity {

    private static final String CLOUD_URL = "https://manisoft-lumina-a6sk.onrender.com";
    private static final String LOCAL_URL = "http://127.0.0.1:8080";
    private static final String OFFLINE_ASSET_URL = "file:///android_asset/offline/index.html";
    private static final String PREFS_NAME = "lumina_prefs";
    private static final String KEY_SERVER_URL = "server_url";
    private static final String KEY_SYNC_QUEUE = "offline_sync_queue";

    private WebView webView;
    private FrameLayout rootLayout;
    private LinearLayout splashOverlay;
    private ProgressBar loadingProgressBar;
    private TextView splashStatusText;
    private Button localDetectBtn;

    private String currentServerUrl;
    private boolean splashDismissed = false;
    private boolean inOfflineMode = false;
    private boolean onlineLoadCompleted = false;
    private long lastBackPressMs = 0L;
    private ValueCallback<Uri[]> filePathCallback;
    private static final int FILE_CHOOSER_REQ = 1001;
    private final Handler mainHandler = new Handler(Looper.getMainLooper());
    private Runnable onlineTimeoutRunnable;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        requestWindowFeature(Window.FEATURE_NO_TITLE);

        SharedPreferences prefs = getSharedPreferences(PREFS_NAME, MODE_PRIVATE);
        currentServerUrl = prefs.getString(KEY_SERVER_URL, CLOUD_URL);

        buildNativeShellUI();
        configureWebView();
        startSmartHybridRouting();
    }

    private void buildNativeShellUI() {
        rootLayout = new FrameLayout(this);
        rootLayout.setBackgroundColor(Color.parseColor("#090d16"));

        webView = new WebView(this);
        rootLayout.addView(webView, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
        ));

        loadingProgressBar = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        loadingProgressBar.setMax(100);
        loadingProgressBar.setVisibility(View.GONE);
        FrameLayout.LayoutParams pbParams = new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, dp(3)
        );
        pbParams.gravity = Gravity.TOP;
        rootLayout.addView(loadingProgressBar, pbParams);

        splashOverlay = new LinearLayout(this);
        splashOverlay.setOrientation(LinearLayout.VERTICAL);
        splashOverlay.setGravity(Gravity.CENTER);
        splashOverlay.setBackgroundColor(Color.parseColor("#090d16"));
        splashOverlay.setPadding(dp(28), dp(28), dp(28), dp(28));

        ImageView logo = new ImageView(this);
        logo.setImageResource(R.mipmap.ic_launcher);
        LinearLayout.LayoutParams logoParams = new LinearLayout.LayoutParams(dp(96), dp(96));
        logoParams.bottomMargin = dp(18);
        splashOverlay.addView(logo, logoParams);

        TextView title = new TextView(this);
        title.setText("LUMINA");
        title.setTextColor(Color.parseColor("#f8fafc"));
        title.setTextSize(30);
        title.setTypeface(null, Typeface.BOLD);
        title.setGravity(Gravity.CENTER);
        splashOverlay.addView(title);

        TextView subtitle = new TextView(this);
        subtitle.setText("21 Cognitive Arenas • Hybrid Online + Offline");
        subtitle.setTextColor(Color.parseColor("#38bdf8"));
        subtitle.setTextSize(14);
        subtitle.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams subParams = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT
        );
        subParams.topMargin = dp(6);
        subParams.bottomMargin = dp(22);
        splashOverlay.addView(subtitle, subParams);

        ProgressBar spinner = new ProgressBar(this);
        splashOverlay.addView(spinner);

        splashStatusText = new TextView(this);
        splashStatusText.setText("Checking connectivity...");
        splashStatusText.setTextColor(Color.parseColor("#94a3b8"));
        splashStatusText.setTextSize(13);
        splashStatusText.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams stParams = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT
        );
        stParams.topMargin = dp(14);
        splashOverlay.addView(splashStatusText, stParams);

        localDetectBtn = makeRoundedButton("📡 Local Offline Hub Detected", "#10b981", "#090d16");
        localDetectBtn.setVisibility(View.GONE);
        LinearLayout.LayoutParams ldParams = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT
        );
        ldParams.topMargin = dp(16);
        localDetectBtn.setOnClickListener(v -> switchServerUrl(LOCAL_URL));
        splashOverlay.addView(localDetectBtn, ldParams);

        Button offlineNowBtn = makeRoundedButton("🎨 Open Offline Studio Now", "#ec4899", "#ffffff");
        LinearLayout.LayoutParams offParams = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT
        );
        offParams.topMargin = dp(14);
        offlineNowBtn.setOnClickListener(v -> enterOfflineMode("Switched to Offline Studio"));
        splashOverlay.addView(offlineNowBtn, offParams);

        Button switchBtn = makeRoundedButton("⚙ Server Settings", "#1e293b", "#cbd5e1");
        LinearLayout.LayoutParams swParams = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT
        );
        swParams.topMargin = dp(10);
        switchBtn.setOnClickListener(v -> showServerDialog());
        splashOverlay.addView(switchBtn, swParams);

        rootLayout.addView(splashOverlay, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
        ));

        setContentView(rootLayout);
    }

    private Button makeRoundedButton(String text, String bgHex, String fgHex) {
        Button btn = new Button(this);
        btn.setText(text);
        btn.setTextColor(Color.parseColor(fgHex));
        btn.setTextSize(14);
        btn.setTypeface(null, Typeface.BOLD);
        btn.setPadding(dp(20), dp(12), dp(20), dp(12));
        btn.setAllCaps(false);
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(Color.parseColor(bgHex));
        bg.setCornerRadius(dp(24));
        btn.setBackground(bg);
        return btn;
    }

    @SuppressWarnings("SetJavaScriptEnabled")
    private void configureWebView() {
        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setDatabaseEnabled(true);
        settings.setMediaPlaybackRequiresUserGesture(false);
        settings.setAllowFileAccess(true);
        settings.setUseWideViewPort(true);
        settings.setLoadWithOverviewMode(true);
        settings.setSupportZoom(true);
        settings.setBuiltInZoomControls(true);
        settings.setDisplayZoomControls(false);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.LOLLIPOP) {
            settings.setMixedContentMode(WebSettings.MIXED_CONTENT_COMPATIBILITY_MODE);
        }

        CookieManager cookieManager = CookieManager.getInstance();
        cookieManager.setAcceptCookie(true);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.LOLLIPOP) {
            cookieManager.setAcceptThirdPartyCookies(webView, true);
        }

        webView.addJavascriptInterface(new LuminaAndroidBridge(), "LuminaAndroidBridge");

        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onProgressChanged(WebView view, int newProgress) {
                if (newProgress < 100) {
                    loadingProgressBar.setVisibility(View.VISIBLE);
                    loadingProgressBar.setProgress(newProgress);
                } else {
                    loadingProgressBar.setVisibility(View.GONE);
                    dismissSplash();
                }
            }

            @Override
            public boolean onShowFileChooser(WebView webView, ValueCallback<Uri[]> filePathCallback, FileChooserParams fileChooserParams) {
                MainActivity.this.filePathCallback = filePathCallback;
                try {
                    Intent intent = fileChooserParams.createIntent();
                    startActivityForResult(intent, FILE_CHOOSER_REQ);
                    return true;
                } catch (Exception e) {
                    MainActivity.this.filePathCallback = null;
                    return false;
                }
            }
        });

        webView.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                String url = uri.toString();
                if (url.startsWith("file:///android_asset/")) {
                    return false;
                }
                if (url.startsWith("http://") || url.startsWith("https://")) {
                    String host = uri.getHost() != null ? uri.getHost() : "";
                    if (url.contains("wa.me") || url.contains("whatsapp.com")) {
                        openExternalUrl(url);
                        return true;
                    }
                    if (host.contains("onrender.com") || host.equals("127.0.0.1") || host.equals("localhost")
                            || host.startsWith("192.168.") || host.startsWith("10.")) {
                        return false;
                    }
                    if (currentServerUrl.contains(host)) {
                        return false;
                    }
                    openExternalUrl(url);
                    return true;
                }
                openExternalUrl(url);
                return true;
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                super.onPageFinished(view, url);
                if (url != null && !url.startsWith("file:///android_asset/")) {
                    onlineLoadCompleted = true;
                    cancelOnlineTimeout();
                }
                dismissSplash();
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.LOLLIPOP) {
                    CookieManager.getInstance().flush();
                }
                view.evaluateJavascript(
                        "window.print = function(){ if(window.LuminaAndroidBridge){ window.LuminaAndroidBridge.printPage(); } };",
                        null
                );
            }

            @Override
            public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
                super.onReceivedError(view, request, error);
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                    if (request != null && request.isForMainFrame() && !inOfflineMode) {
                        enterOfflineMode("Connection unavailable — launched Offline Studio");
                    }
                }
            }
        });

        webView.setDownloadListener(new DownloadListener() {
            @Override
            public void onDownloadStart(String url, String userAgent, String contentDisposition, String mimeType, long contentLength) {
                if (url != null && url.startsWith("data:image/png;base64,")) {
                    new LuminaAndroidBridge().saveBase64Png(url, "lumina-neurocanvas-" + System.currentTimeMillis() + ".png");
                    return;
                }
                try {
                    DownloadManager.Request req = new DownloadManager.Request(Uri.parse(url));
                    req.setMimeType(mimeType);
                    req.addRequestHeader("User-Agent", userAgent);
                    req.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
                    req.setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS, "lumina-file-" + System.currentTimeMillis());
                    DownloadManager dm = (DownloadManager) getSystemService(Context.DOWNLOAD_SERVICE);
                    if (dm != null) dm.enqueue(req);
                    Toast.makeText(MainActivity.this, "Downloading file to Downloads...", Toast.LENGTH_SHORT).show();
                } catch (Exception e) {
                    openExternalUrl(url);
                }
            }
        });
    }

    private void startSmartHybridRouting() {
        new Thread(() -> {
            boolean localUp = isHealthOk(LOCAL_URL);
            boolean netUp = isNetworkAvailable();

            runOnUiThread(() -> {
                if (localUp && !LOCAL_URL.equals(currentServerUrl) && localDetectBtn != null) {
                    localDetectBtn.setVisibility(View.VISIBLE);
                }
                if (LOCAL_URL.equals(currentServerUrl) && localUp) {
                    loadOnlineServer(LOCAL_URL);
                } else if (netUp) {
                    loadOnlineServer(currentServerUrl);
                } else if (localUp) {
                    loadOnlineServer(LOCAL_URL);
                } else {
                    enterOfflineMode("No data detected — Offline Cognitive Suite active");
                }
            });
        }).start();
    }

    private boolean isHealthOk(String baseUrl) {
        try {
            HttpURLConnection conn = (HttpURLConnection) new URL(baseUrl + "/health").openConnection();
            conn.setConnectTimeout(800);
            conn.setReadTimeout(800);
            int code = conn.getResponseCode();
            conn.disconnect();
            return code == 200;
        } catch (Exception e) {
            return false;
        }
    }

    private boolean isNetworkAvailable() {
        try {
            ConnectivityManager cm = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
            if (cm == null) return false;
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                Network nw = cm.getActiveNetwork();
                if (nw == null) return false;
                NetworkCapabilities caps = cm.getNetworkCapabilities(nw);
                return caps != null && (caps.hasTransport(NetworkCapabilities.TRANSPORT_WIFI)
                        || caps.hasTransport(NetworkCapabilities.TRANSPORT_CELLULAR)
                        || caps.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET));
            } else {
                NetworkInfo info = cm.getActiveNetworkInfo();
                return info != null && info.isConnected();
            }
        } catch (Exception e) {
            return false;
        }
    }

    private void loadOnlineServer(String url) {
        inOfflineMode = false;
        onlineLoadCompleted = false;
        splashStatusText.setText("Connecting to " + url + " ...");
        webView.loadUrl(url);
        cancelOnlineTimeout();
        onlineTimeoutRunnable = () -> {
            if (!onlineLoadCompleted && !inOfflineMode) {
                enterOfflineMode("Server slow or unreachable — switched to Offline Studio");
            }
        };
        mainHandler.postDelayed(onlineTimeoutRunnable, 8000);
    }

    private void cancelOnlineTimeout() {
        if (onlineTimeoutRunnable != null) {
            mainHandler.removeCallbacks(onlineTimeoutRunnable);
            onlineTimeoutRunnable = null;
        }
    }

    private void enterOfflineMode(String toastMsg) {
        cancelOnlineTimeout();
        inOfflineMode = true;
        webView.loadUrl(OFFLINE_ASSET_URL);
        dismissSplash();
        if (toastMsg != null && !toastMsg.isEmpty()) {
            Toast.makeText(this, toastMsg, Toast.LENGTH_SHORT).show();
        }
    }

    private void dismissSplash() {
        if (splashDismissed) return;
        splashDismissed = true;
        splashOverlay.animate().alpha(0f).setDuration(240).withEndAction(() -> splashOverlay.setVisibility(View.GONE)).start();
    }

    private void switchServerUrl(String url) {
        String clean = url == null ? CLOUD_URL : url.trim();
        if (!clean.startsWith("http://") && !clean.startsWith("https://")) {
            clean = "http://" + clean;
        }
        currentServerUrl = clean;
        getSharedPreferences(PREFS_NAME, MODE_PRIVATE).edit().putString(KEY_SERVER_URL, clean).apply();
        splashDismissed = false;
        splashOverlay.setAlpha(1f);
        splashOverlay.setVisibility(View.VISIBLE);
        loadOnlineServer(clean);
    }

    private void showServerDialog() {
        AlertDialog.Builder b = new AlertDialog.Builder(this);
        b.setTitle("Lumina Mode & Server");
        final EditText input = new EditText(this);
        input.setText(currentServerUrl);
        input.setHint("http://192.168.1.50:8080");
        b.setView(input);

        b.setPositiveButton("Connect URL", (d, w) -> switchServerUrl(input.getText().toString()));
        b.setNeutralButton("Offline Studio", (d, w) -> enterOfflineMode("Offline Cognitive Suite active"));
        b.setNegativeButton("Cloud Default", (d, w) -> switchServerUrl(CLOUD_URL));
        b.show();
    }

    private void openExternalUrl(String url) {
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url)));
        } catch (Exception e) {
            Toast.makeText(this, "Cannot open link: " + url, Toast.LENGTH_SHORT).show();
        }
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == FILE_CHOOSER_REQ && filePathCallback != null) {
            Uri[] results = null;
            if (resultCode == RESULT_OK && data != null && data.getData() != null) {
                results = new Uri[]{data.getData()};
            }
            filePathCallback.onReceiveValue(results);
            filePathCallback = null;
        }
    }

    @Override
    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) {
            webView.goBack();
            return;
        }
        long now = System.currentTimeMillis();
        if (now - lastBackPressMs < 2000) {
            super.onBackPressed();
        } else {
            lastBackPressMs = now;
            Toast.makeText(this, "Press Back again to exit Lumina", Toast.LENGTH_SHORT).show();
        }
    }

    private int dp(int val) {
        return Math.round(val * getResources().getDisplayMetrics().density);
    }

    public class LuminaAndroidBridge {
        @JavascriptInterface
        public void saveBase64Png(final String dataUrl, final String filename) {
            try {
                String cleanB64 = dataUrl.contains(",") ? dataUrl.split(",", 2)[1] : dataUrl;
                byte[] bytes = Base64.decode(cleanB64, Base64.DEFAULT);
                String safeName = (filename != null && !filename.trim().isEmpty())
                        ? filename.replaceAll("[^a-zA-Z0-9._-]", "_")
                        : "lumina-artwork-" + System.currentTimeMillis() + ".png";

                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    ContentValues cv = new ContentValues();
                    cv.put(MediaStore.Downloads.DISPLAY_NAME, safeName);
                    cv.put(MediaStore.Downloads.MIME_TYPE, "image/png");
                    cv.put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS + "/Lumina");
                    Uri uri = getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, cv);
                    if (uri != null) {
                        try (OutputStream os = getContentResolver().openOutputStream(uri)) {
                            if (os != null) os.write(bytes);
                        }
                    }
                } else {
                    File dir = new File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS), "Lumina");
                    if (!dir.exists()) dir.mkdirs();
                    File out = new File(dir, safeName);
                    try (FileOutputStream fos = new FileOutputStream(out)) {
                        fos.write(bytes);
                    }
                }
                runOnUiThread(() -> Toast.makeText(MainActivity.this, "Saved to Downloads/Lumina/" + safeName, Toast.LENGTH_LONG).show());
            } catch (Exception e) {
                runOnUiThread(() -> Toast.makeText(MainActivity.this, "Save failed: " + e.getMessage(), Toast.LENGTH_SHORT).show());
            }
        }

        @JavascriptInterface
        public void appendOfflineSyncEvent(final String jsonEvent) {
            try {
                SharedPreferences prefs = getSharedPreferences(PREFS_NAME, MODE_PRIVATE);
                String raw = prefs.getString(KEY_SYNC_QUEUE, "[]");
                JSONArray arr = new JSONArray(raw);
                arr.put(new JSONObject(jsonEvent));
                while (arr.length() > 40) {
                    arr.remove(0);
                }
                prefs.edit().putString(KEY_SYNC_QUEUE, arr.toString()).apply();
            } catch (Exception ignored) {
            }
        }

        @JavascriptInterface
        public String getOfflineSyncQueue() {
            return getSharedPreferences(PREFS_NAME, MODE_PRIVATE).getString(KEY_SYNC_QUEUE, "[]");
        }

        @JavascriptInterface
        public void clearOfflineSyncQueue() {
            getSharedPreferences(PREFS_NAME, MODE_PRIVATE).edit().remove(KEY_SYNC_QUEUE).apply();
        }

        @JavascriptInterface
        public void goOnline() {
            runOnUiThread(() -> {
                if (!isNetworkAvailable() && !isHealthOkSync()) {
                    Toast.makeText(MainActivity.this, "Turn on mobile data or Wi-Fi to go online", Toast.LENGTH_SHORT).show();
                    return;
                }
                splashDismissed = false;
                splashOverlay.setAlpha(1f);
                splashOverlay.setVisibility(View.VISIBLE);
                loadOnlineServer(currentServerUrl);
            });
        }

        @JavascriptInterface
        public void goOffline() {
            runOnUiThread(() -> enterOfflineMode("Switched to Offline Studio"));
        }

        @JavascriptInterface
        public void openServerSettings() {
            runOnUiThread(MainActivity.this::showServerDialog);
        }

        @JavascriptInterface
        public void printPage() {
            runOnUiThread(() -> {
                try {
                    PrintManager pm = (PrintManager) getSystemService(Context.PRINT_SERVICE);
                    if (pm != null && webView != null) {
                        PrintDocumentAdapter adapter = webView.createPrintDocumentAdapter("Lumina Academic Document");
                        pm.print("Lumina Academic Document", adapter, new PrintAttributes.Builder().build());
                    }
                } catch (Exception ignored) {
                }
            });
        }
    }

    private boolean isHealthOkSync() {
        final boolean[] ok = {false};
        Thread t = new Thread(() -> ok[0] = isHealthOk(LOCAL_URL));
        t.start();
        try { t.join(900); } catch (InterruptedException ignored) {}
        return ok[0];
    }
}
