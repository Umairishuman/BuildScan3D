package com.buildscan3d.app;

import android.content.Context;
import android.preference.PreferenceManager;
import java.io.IOException;
import okhttp3.Interceptor;
import okhttp3.Request;
import okhttp3.Response;

/**
 * Shared upload token (D-111, docs/SECURITY.md S1): typed in the Server tab, sent on every request to the upload
 * server as header {@value #HEADER} (server/main.py checks it on the requests that change something when
 * BUILDSCAN_UPLOAD_TOKEN is set; on reads it is ignored). An empty token sends no header at all, exactly as before.
 * Never log the token. Only the server clients use {@link #INTERCEPTOR}; the GitHub update check does not.
 */
final class UploadToken {
  static final String HEADER = "X-BuildScan-Token";
  static final String PREF = "upload_token";

  private static volatile String current = "";
  private static volatile boolean loaded = false;

  private UploadToken() {}

  /** What is stored and sent: trimmed (the server trims too), line breaks removed (illegal in a header). */
  static String clean(String raw) {
    if (raw == null) return "";
    return raw.replace("\r", "").replace("\n", "").trim();
  }

  /** The request with the token header, or the same request when the token is empty. */
  static Request apply(Request req, String token) {
    String t = clean(token);
    if (t.isEmpty()) return req;
    return req.newBuilder().header(HEADER, t).build();
  }

  /** Reads the saved token once per process (call from any screen that talks to the server). */
  static void load(Context ctx) {
    if (loaded) return;
    current = clean(PreferenceManager.getDefaultSharedPreferences(ctx).getString(PREF, ""));
    loaded = true;
  }

  static String get(Context ctx) {
    load(ctx);
    return current;
  }

  /** Saves the token ("" = none) and uses it from the next request on. */
  static void save(Context ctx, String raw) {
    String t = clean(raw);
    PreferenceManager.getDefaultSharedPreferences(ctx).edit().putString(PREF, t).apply();
    current = t;
    loaded = true;
  }

  /** Adds the header to every request of the OkHttp client it is added to. */
  static final Interceptor INTERCEPTOR = new Interceptor() {
    @Override
    public Response intercept(Chain chain) throws IOException {
      return chain.proceed(apply(chain.request(), current));
    }
  };
}
