package cn.terraarchives.babel;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.text.TextUtils;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;

/** An offline, one-origin viewer. No network, storage or JavaScript bridge permissions. */
@SuppressWarnings("deprecation") // Retain API 24 back dispatch and restrict legacy WebView access.
public final class Archive extends Activity {
    private static final String HOME = "file:///android_asset/index.html";
    private static final String READER = "file:///android_asset/read.html";
    private FrameLayout frame;
    private WebView browser;
    private boolean backPending;
    private View customView;
    private WebChromeClient.CustomViewCallback exitFull;

    private static boolean atPage(String page, Uri uri) {
        return "file".equals(uri.getScheme()) && TextUtils.isEmpty(uri.getAuthority()) &&
               Uri.parse(page).getPath().equals(uri.getPath());
    }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        frame = new FrameLayout(this);
        frame.setBackgroundColor(0xff0c1015);
        browser = new WebView(this);
        browser.setBackgroundColor(0xff0c1015);
        browser.setOverScrollMode(View.OVER_SCROLL_NEVER);
        frame.addView(browser, new FrameLayout.LayoutParams(-1, -1));

        // Android 15 enforces edge-to-edge windows. Do not cover the page with system bars.
        if (Build.VERSION.SDK_INT >= 35) {
            frame.setOnApplyWindowInsetsListener((v, insets) -> {
                android.graphics.Insets pad = insets.getInsets(WindowInsets.Type.systemBars()
                    | WindowInsets.Type.displayCutout() | WindowInsets.Type.ime());
                v.setPadding(pad.left, pad.top, pad.right, pad.bottom);
                return WindowInsets.CONSUMED;
            });
        }
        setContentView(frame);
        WebSettings settings = browser.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setMediaPlaybackRequiresUserGesture(false);
        settings.setAllowContentAccess(false);
        // file:///android_asset remains available without access to the rest of the filesystem.
        settings.setAllowFileAccess(false);
        settings.setAllowFileAccessFromFileURLs(false);
        settings.setAllowUniversalAccessFromFileURLs(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        browser.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onShowCustomView(View view, CustomViewCallback callback) {
                if (customView != null) {
                    callback.onCustomViewHidden();
                    return;
                }
                customView = view;
                exitFull = callback;
                frame.addView(view, new FrameLayout.LayoutParams(-1, -1));
                hideSystemBars(true);
            }
            @Override
            public void onHideCustomView() {
                leaveFullScreen();
            }
        });
        browser.setWebViewClient(new WebViewClient() {
            @Override public void onPageFinished(WebView web, String url) {
                if (atPage(HOME, Uri.parse(url))) web.clearHistory();
            }
            @Override
            public boolean shouldOverrideUrlLoading(WebView web, WebResourceRequest request) {
                Uri uri = request.getUrl();
                if (atPage(READER, uri) || atPage(HOME, uri)) return false;
                if (request.isForMainFrame() && request.hasGesture() &&
                    "https".equalsIgnoreCase(uri.getScheme()) && uri.getHost() != null) {
                    try {
                        startActivity(new Intent(Intent.ACTION_VIEW, uri)
                            .addCategory(Intent.CATEGORY_BROWSABLE));
                    } catch (ActivityNotFoundException ex) {
                        Toast.makeText(Archive.this, "未找到可打开链接的浏览器", Toast.LENGTH_SHORT).show();
                    }
                }
                return true;
            }
        });
        browser.loadUrl(HOME);
    }

    private void hideSystemBars(boolean enabled) {
        if (Build.VERSION.SDK_INT >= 30) {
            WindowInsetsController control = getWindow().getInsetsController();
            if (control == null) return;
            if (enabled) {
                control.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
                control.hide(WindowInsets.Type.systemBars());
            } else {
                control.show(WindowInsets.Type.systemBars());
            }
        } else {
            frame.setSystemUiVisibility(enabled
                ? View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                    | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                : View.SYSTEM_UI_FLAG_VISIBLE);
        }
    }

    private void leaveFullScreen() {
        if (customView == null) return;
        WebChromeClient.CustomViewCallback callback = exitFull;
        exitFull = null;
        frame.removeView(customView);
        customView = null;
        hideSystemBars(false);
        callback.onCustomViewHidden();
    }

    @Override
    public void onBackPressed() {
        if (customView != null) {
            leaveFullScreen();
            return;
        }
        if (backPending) return;
        backPending = true;
        browser.evaluateJavascript("typeof window.terraBack === 'function' && window.terraBack() === true",
            handled -> {
                backPending = false;
                if (browser == null || "true".equals(handled)) return;
                if (browser.canGoBack()) browser.goBack();
                else if (browser.getUrl() != null && atPage(READER, Uri.parse(browser.getUrl()))) {
                    browser.evaluateJavascript("location.replace('index.html')", null);
                } else moveTaskToBack(true);
            });
    }

    @Override protected void onPause() {
        browser.onPause();
        super.onPause();
    }

    @Override protected void onResume() {
        super.onResume();
        browser.onResume();
    }

    @Override protected void onDestroy() {
        leaveFullScreen();
        frame.removeView(browser);
        browser.destroy();
        browser = null;
        super.onDestroy();
    }
}
