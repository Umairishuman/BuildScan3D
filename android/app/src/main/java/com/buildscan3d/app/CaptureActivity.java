/*
 * Copyright 2017 Google LLC
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *      http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

package com.buildscan3d.app;

import android.content.DialogInterface;
import android.content.Intent;
import android.content.res.Resources;
import android.media.Image;
import android.opengl.GLES30;
import android.opengl.GLSurfaceView;
import android.opengl.Matrix;
import android.os.Bundle;
import android.util.Log;
import android.view.MenuItem;
import android.view.MotionEvent;
import android.view.View;
import android.widget.ImageButton;
import android.widget.PopupMenu;
import android.widget.Toast;
import androidx.appcompat.app.AlertDialog;
import androidx.appcompat.app.AppCompatActivity;
import com.google.ar.core.Anchor;
import com.google.ar.core.ArCoreApk;
import com.google.ar.core.ArCoreApk.Availability;
import com.google.ar.core.Camera;
import com.google.ar.core.CameraConfig;
import com.google.ar.core.CameraConfigFilter;
import com.google.ar.core.Config;
import com.google.ar.core.Config.InstantPlacementMode;
import com.google.ar.core.DepthPoint;
import com.google.ar.core.Frame;
import com.google.ar.core.HitResult;
import com.google.ar.core.InstantPlacementPoint;
import com.google.ar.core.LightEstimate;
import com.google.ar.core.Plane;
import com.google.ar.core.Point;
import com.google.ar.core.Point.OrientationMode;
import com.google.ar.core.PointCloud;
import com.google.ar.core.Pose;
import com.google.ar.core.Session;
import com.google.ar.core.Trackable;
import com.google.ar.core.TrackingState;
import com.buildscan3d.app.common.helpers.CameraPermissionHelper;
import com.buildscan3d.app.common.helpers.DepthSettings;
import com.buildscan3d.app.common.helpers.DisplayRotationHelper;
import com.buildscan3d.app.common.helpers.FullScreenHelper;
import com.buildscan3d.app.common.helpers.InstantPlacementSettings;
import com.buildscan3d.app.common.helpers.SnackbarHelper;
import com.buildscan3d.app.common.helpers.TapHelper;
import com.buildscan3d.app.common.helpers.TrackingStateHelper;
import com.buildscan3d.app.common.samplerender.Framebuffer;
import com.buildscan3d.app.common.samplerender.GLError;
import com.buildscan3d.app.common.samplerender.Mesh;
import com.buildscan3d.app.common.samplerender.SampleRender;
import com.buildscan3d.app.common.samplerender.Shader;
import com.buildscan3d.app.common.samplerender.Texture;
import com.buildscan3d.app.common.samplerender.VertexBuffer;
import com.buildscan3d.app.common.samplerender.arcore.BackgroundRenderer;
import com.buildscan3d.app.common.samplerender.arcore.PlaneRenderer;
import com.buildscan3d.app.common.samplerender.arcore.SpecularCubemapFilter;
import com.google.ar.core.exceptions.CameraNotAvailableException;
import com.google.ar.core.exceptions.NotYetAvailableException;
import com.google.ar.core.exceptions.UnavailableApkTooOldException;
import com.google.ar.core.exceptions.UnavailableArcoreNotInstalledException;
import com.google.ar.core.exceptions.UnavailableDeviceNotCompatibleException;
import com.google.ar.core.exceptions.UnavailableSdkTooOldException;
import com.google.ar.core.exceptions.UnavailableUserDeclinedInstallationException;
import java.io.IOException;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;

/**
 * This is a simple example that shows how to create an augmented reality (AR) application using the
 * ARCore API. The application will display any detected planes and will allow the user to tap on a
 * plane to place a 3D model.
 */
public class CaptureActivity extends AppCompatActivity implements SampleRender.Renderer {

  // --- Recording State Variables - BLAZING ---
  private boolean isRecording = false;
  private UpdateChecker updateChecker;
  private java.io.File currentDatasetDir;
  private CaptureLogger captureLogger;
  // Live capture IQA
  private final QualityMonitor qualityMonitor = new QualityMonitor();
  private android.widget.TextView qualityText;
  private android.widget.TextView coverageText;
  private long lastQualityUiNs = 0;
  private long lastBuzzMs = 0;
  private QualityMonitor.Level lastLevel = QualityMonitor.Level.GOOD;
  // Live coverage overlay (which surfaces still need filming from more directions)
  private final CoverageMap coverageMap = new CoverageMap();
  private CoverageOverlayView coverageOverlay;
  private long lastCoverageNs = 0;
  private final float[] coverageMvp = new float[16];
  // The coverage dots are drawn by the GL renderer every camera frame from their WORLD positions, with the current
  // camera matrices. Until 2026-11-15 they were screen positions computed twice a second and drawn on a Canvas
  // overlay, so between updates they stayed put while the camera image moved: they lagged and slid ("floated").
  // The visible-voxel search (whole map + occlusion grid) runs on coverageExec, off the GL thread, ~5 Hz.
  private final java.util.concurrent.ExecutorService coverageExec =
      java.util.concurrent.Executors.newSingleThreadExecutor();
  private final java.util.concurrent.atomic.AtomicBoolean coverageBusy =
      new java.util.concurrent.atomic.AtomicBoolean(false);
  private final java.util.concurrent.atomic.AtomicReference<CoverageMap.Projection> coveragePending =
      new java.util.concurrent.atomic.AtomicReference<>();
  private volatile boolean coverageClear = false;
  private Shader coverageShader;
  private final VertexBuffer[] coverageBuffers = new VertexBuffer[3];
  // Live capture guidance (D-107): ticked on coverageExec right after the projection, never on the GL thread.
  // The UI (arrow, mini-map, cards) reads guidanceLatest; it is added in Track D step 3.
  private final com.buildscan3d.app.guidance.CoveragePlanner planner =
      new com.buildscan3d.app.guidance.CoveragePlanner();
  private final java.util.concurrent.atomic.AtomicReference<com.buildscan3d.app.guidance.GuidanceState>
      guidanceLatest = new java.util.concurrent.atomic.AtomicReference<>();
  private volatile int qualitySeverity = 0;   // QualityMonitor.Level ordinal: 0 GOOD, 1 WARN, 2 BAD
  private final long guidanceT0 = System.nanoTime();
  private final Mesh[] coverageMeshes = new Mesh[3];
  private final int[] coverageCounts = new int[3];
  // red = seen from 1 azimuth direction, yellow = 2, green = 3+ (CoverageMap.RED / YELLOW / GREEN, alpha 0xCC; D-113)
  private static final float[][] COVERAGE_COLORS = {
      {0xE5 / 255f, 0x39 / 255f, 0x35 / 255f, 0.8f},
      {0xFD / 255f, 0xD8 / 255f, 0x35 / 255f, 0.8f},
      {0x43 / 255f, 0xA0 / 255f, 0x47 / 255f, 0.8f}};
  private View recordToggleButton;
  private android.widget.TextView recordTimerText;
  private android.widget.TextView cameraInfoText;
  private com.google.ar.core.CameraConfig selectedCameraConfig = null;
  private boolean userSelectedCameraConfig = false;

  // ADD THE TIMER VARIABLES HERE
  private android.os.Handler timerHandler = new android.os.Handler();
  private long startTime = 0;
  private Runnable timerRunnable = new Runnable() {
    @Override
    public void run() {
      long seconds = (System.currentTimeMillis() - startTime) / 1000;
      String timeStr = String.format("%02d:%02d", seconds / 60, seconds % 60);
      if (recordTimerText != null) {
        recordTimerText.setText(timeStr);
      }
      timerHandler.postDelayed(this, 500);
    }
  };

  private static final String TAG = CaptureActivity.class.getSimpleName();


  private static final float Z_NEAR = 0.1f;
  private static final float Z_FAR = 100f;


  // Rendering. The Renderers are created here, and initialized when the GL surface is created.
  private GLSurfaceView surfaceView;

  private boolean installRequested;

  private Session session;
  private final SnackbarHelper messageSnackbarHelper = new SnackbarHelper();
  private DisplayRotationHelper displayRotationHelper;
  private final TrackingStateHelper trackingStateHelper = new TrackingStateHelper(this);
  private SampleRender render;

  private PlaneRenderer planeRenderer;
  private BackgroundRenderer backgroundRenderer;
  private boolean hasSetTextureNames = false;
  private boolean hasUpdatedCameraInfo = false;

  private final DepthSettings depthSettings = new DepthSettings();
  private boolean[] depthSettingsMenuDialogCheckboxes = new boolean[2];

  // Point Cloud
  private VertexBuffer pointCloudVertexBuffer;
  private Mesh pointCloudMesh;
  private Shader pointCloudShader;
  // Keep track of the last point cloud rendered to avoid updating the VBO if point cloud
  // was not changed.  Do this using the timestamp since we can't compare PointCloud objects.
  private long lastPointCloudTimestamp = 0;
  // Persistent smoothed feature map drawn instead of ARCore's per-update point set (which vanished, flickered and
  // floated). GL thread only; featureMapClear is set from the UI thread (new session world after onResume).
  private final FeatureMap featureMap = new FeatureMap();
  private volatile boolean featureMapClear = false;

  // Temporary matrix allocated here to reduce number of allocations for each frame.
  private final float[] modelMatrix = new float[16];
  private final float[] viewMatrix = new float[16];
  private final float[] projectionMatrix = new float[16];
  private final float[] modelViewMatrix = new float[16]; // view x model
  private final float[] modelViewProjectionMatrix = new float[16]; // projection x view x model

  @Override
  protected void onCreate(Bundle savedInstanceState) {
    super.onCreate(savedInstanceState);
    setContentView(R.layout.activity_main);
    surfaceView = findViewById(R.id.surfaceview);
    displayRotationHelper = new DisplayRotationHelper(/* context= */ this);


    // Set up renderer.
    render = new SampleRender(surfaceView, this, getAssets());

    installRequested = false;

    depthSettings.onCreate(this);
    ImageButton settingsButton = findViewById(R.id.settings_button);
    settingsButton.setOnClickListener(
        new View.OnClickListener() {
          @Override
          public void onClick(View v) {
            PopupMenu popup = new PopupMenu(CaptureActivity.this, v);
            popup.setOnMenuItemClickListener(CaptureActivity.this::settingsMenuClick);
            popup.inflate(R.menu.settings_menu);
            popup.show();
          }
        });

    recordTimerText = findViewById(R.id.tv_record_timer);
    recordToggleButton = findViewById(R.id.btn_record_toggle);
    cameraInfoText = findViewById(R.id.tv_camera_info);
    qualityText = findViewById(R.id.tv_quality);
    coverageText = findViewById(R.id.tv_coverage);
    coverageOverlay = findViewById(R.id.coverage_overlay);

    recordToggleButton.setOnClickListener(
        v -> {
          if (isRecording) {
            stopRecording();
          } else {
            startRecording();
          }
        });

    BottomNav.attach(this, BottomNav.Tab.CAPTURE);
    updateChecker = new UpdateChecker(this);
    updateChecker.showWhatsNewIfUpdated();   // once after an update; the update check itself runs in onResume
  }

  /** Menu button to launch feature specific settings. */
  protected boolean settingsMenuClick(MenuItem item) {
    if (item.getItemId() == R.id.camera_settings) {
      launchCameraSettingsMenuDialog();
      return true;
    } else if (item.getItemId() == R.id.depth_settings) {
      launchDepthSettingsMenuDialog();
      return true;
    } else if (item.getItemId() == R.id.server_settings) {
      startActivity(new Intent(this, ServerActivity.class));
      return true;
    } else if (item.getItemId() == R.id.check_updates) {
      new UpdateChecker(this).check(true);
      return true;
    }
    return false;
  }


  @Override
  protected void onDestroy() {
    if (session != null) {
      // Explicitly close ARCore Session to release native resources.
      // Review the API reference for important considerations before calling close() in apps with
      // more complicated lifecycle requirements:
      // https://developers.google.com/ar/reference/java/arcore/reference/com/google/ar/core/Session#close()
      session.close();
      session = null;
    }
    coverageExec.shutdownNow();

    super.onDestroy();
  }

  // CODE INJECTION - Blazing (Corrected for High-Res & 60 FPS Selection)
  private void applyCameraSettings(Session session, boolean prefer60Fps) {
    if (userSelectedCameraConfig && selectedCameraConfig != null) {
      try {
        session.setCameraConfig(selectedCameraConfig);
        android.util.Size size = selectedCameraConfig.getImageSize();
        int fps = selectedCameraConfig.getFpsRange().getUpper();
        String cameraInfoStr = String.format(java.util.Locale.US, "%dx%d @ %d FPS", size.getWidth(), size.getHeight(), fps);
        runOnUiThread(() -> {
          if (cameraInfoText != null) {
            cameraInfoText.setText(cameraInfoStr);
          }
        });
      } catch (Exception e) {
        Log.e(TAG, "Error applying user selected camera config", e);
      }
      return;
    }

    CameraConfigFilter filter = new CameraConfigFilter(session);
    if (prefer60Fps) {
      filter.setTargetFps(java.util.EnumSet.of(CameraConfig.TargetFps.TARGET_FPS_60, CameraConfig.TargetFps.TARGET_FPS_30));
    } else {
      filter.setTargetFps(java.util.EnumSet.of(CameraConfig.TargetFps.TARGET_FPS_30));
    }

    List<CameraConfig> supportedConfigs = session.getSupportedCameraConfigs(filter);

    if (supportedConfigs.isEmpty()) {
      // Fallback to all supported configs without TargetFps filter
      supportedConfigs = session.getSupportedCameraConfigs(new CameraConfigFilter(session));
    }

    if (!supportedConfigs.isEmpty()) {
      CameraConfig bestConfig = supportedConfigs.get(0);
      int maxPixels = 0;
      int maxFps = 0;

      // Iterate through all supported configs to find highest resolution AND highest FPS
      for (CameraConfig config : supportedConfigs) {
        android.util.Size imageSize = config.getImageSize();
        int pixels = imageSize.getWidth() * imageSize.getHeight();
        int fps = config.getFpsRange().getUpper();

        Log.i(TAG, "Available CameraConfig: " + imageSize.getWidth() + "x" + imageSize.getHeight() + " FPS range: " + config.getFpsRange());

        if (pixels > maxPixels || (pixels == maxPixels && fps > maxFps)) {
          maxPixels = pixels;
          maxFps = fps;
          bestConfig = config;
        }
      }

      selectedCameraConfig = bestConfig;
      session.setCameraConfig(bestConfig);
      android.util.Size finalSize = bestConfig.getImageSize();
      android.util.Range<Integer> fpsRange = bestConfig.getFpsRange();
      int fps = fpsRange.getUpper();
      String cameraInfoStr = String.format(java.util.Locale.US, "%dx%d @ %d FPS", finalSize.getWidth(), finalSize.getHeight(), fps);
      Log.i(TAG, "Selected Camera Config: " + cameraInfoStr);

      runOnUiThread(() -> {
        if (cameraInfoText != null) {
          cameraInfoText.setText(cameraInfoStr);
        }
      });
    }
  }

  private void launchCameraSettingsMenuDialog() {
    if (session == null) return;

    List<CameraConfig> rawConfigs = session.getSupportedCameraConfigs(new CameraConfigFilter(session));
    if (rawConfigs.isEmpty()) {
      Toast.makeText(this, "No camera configs available", Toast.LENGTH_SHORT).show();
      return;
    }

    // Copy to mutable list because ARCore returns an unmodifiable list
    List<CameraConfig> configs = new ArrayList<>(rawConfigs);

    // Sort by Resolution descending, then FPS descending
    configs.sort((c1, c2) -> {
      int p1 = c1.getImageSize().getWidth() * c1.getImageSize().getHeight();
      int p2 = c2.getImageSize().getWidth() * c2.getImageSize().getHeight();
      if (p1 != p2) {
        return Integer.compare(p2, p1);
      }
      return Integer.compare(c2.getFpsRange().getUpper(), c1.getFpsRange().getUpper());
    });

    String[] displayNames = new String[configs.size()];
    int currentSelectedIndex = 0;

    CameraConfig currentActive = selectedCameraConfig;
    if (currentActive == null) {
      try {
        currentActive = session.getCameraConfig();
      } catch (Exception ignored) {}
    }

    for (int i = 0; i < configs.size(); i++) {
      CameraConfig c = configs.get(i);
      android.util.Size size = c.getImageSize();
      int fps = c.getFpsRange().getUpper();
      displayNames[i] = String.format(java.util.Locale.US, "%dx%d @ %d FPS (FPS range: %d-%d)",
          size.getWidth(), size.getHeight(), fps, c.getFpsRange().getLower(), c.getFpsRange().getUpper());

      if (currentActive != null &&
          c.getImageSize().equals(currentActive.getImageSize()) &&
          c.getFpsRange().equals(currentActive.getFpsRange())) {
        currentSelectedIndex = i;
      }
    }

    final int[] choice = new int[] { currentSelectedIndex };

    new AlertDialog.Builder(this)
        .setTitle("Select Camera Resolution & FPS")
        .setSingleChoiceItems(displayNames, currentSelectedIndex, (dialog, which) -> choice[0] = which)
        .setPositiveButton("Apply", (dialog, which) -> {
          int selected = choice[0];
          if (selected >= 0 && selected < configs.size()) {
            selectedCameraConfig = configs.get(selected);
            userSelectedCameraConfig = true;
            applySelectedCameraConfig();
          }
        })
        .setNegativeButton("Cancel", null)
        .show();
  }



  private void applySelectedCameraConfig() {
    if (session == null || selectedCameraConfig == null) return;
    try {
      displayRotationHelper.onPause();
      surfaceView.onPause();
      session.pause();

      session.setCameraConfig(selectedCameraConfig);

      configureSession();
      session.resume();
      surfaceView.onResume();
      displayRotationHelper.onResume();

      android.util.Size size = selectedCameraConfig.getImageSize();
      int fps = selectedCameraConfig.getFpsRange().getUpper();
      String cameraInfoStr = String.format(java.util.Locale.US, "%dx%d @ %d FPS", size.getWidth(), size.getHeight(), fps);
      if (cameraInfoText != null) {
        cameraInfoText.setText(cameraInfoStr);
      }
      Toast.makeText(this, "Applied Camera Config: " + cameraInfoStr, Toast.LENGTH_SHORT).show();
    } catch (Exception e) {
      Log.e(TAG, "Failed to apply selected camera config", e);
      Toast.makeText(this, "Failed to apply camera config: " + e.getMessage(), Toast.LENGTH_SHORT).show();
    }
  }

  @Override
  protected void onResume() {
    super.onResume();
    featureMapClear = true;
    if (!isRecording && updateChecker != null) {
      updateChecker.resumePendingInstall();   // back from "allow installs": continue the waiting update
      updateChecker.checkIfDue();             // at start and on return, at most every 6 h
    }

    if (session == null) {
      Exception exception = null;
      String message = null;
      try {
        // Always check the latest availability.
        Availability availability = ArCoreApk.getInstance().checkAvailability(this);

        // In all other cases, try to install ARCore and handle installation failures.
        if (availability != Availability.SUPPORTED_INSTALLED) {
          switch (ArCoreApk.getInstance().requestInstall(this, !installRequested)) {
            case INSTALL_REQUESTED:
              installRequested = true;
              return;
            case INSTALLED:
              break;
          }
        }

        // ARCore requires camera permissions to operate. If we did not yet obtain runtime
        // permission on Android M and above, now is a good time to ask the user for it.
        if (!CameraPermissionHelper.hasCameraPermission(this)) {
          CameraPermissionHelper.requestCameraPermission(this);
          return;
        }

        // Create the session.
        session = new Session(/* context= */ this);
      } catch (UnavailableArcoreNotInstalledException
               | UnavailableUserDeclinedInstallationException e) {
        message = "Please install ARCore";
        exception = e;
      } catch (UnavailableApkTooOldException e) {
        message = "Please update ARCore";
        exception = e;
      } catch (UnavailableSdkTooOldException e) {
        message = "Please update this app";
        exception = e;
      } catch (UnavailableDeviceNotCompatibleException e) {
        message = "This device does not support AR";
        exception = e;
      } catch (Exception e) {
        message = "Failed to create AR session";
        exception = e;
      }

      if (message != null) {
        messageSnackbarHelper.showError(this, message);
        Log.e(TAG, "Exception creating session", exception);
        return;
      }
    }

    // Note that order matters - see the note in onPause(), the reverse applies here.
    try {
      configureSession();

      // Recording and playback logic has been safely moved to the Start/Stop buttons!

      // Code Injection - Blazing
      applyCameraSettings(session, true);

      hasUpdatedCameraInfo = false;
      session.resume();
    } catch (CameraNotAvailableException e) {
      messageSnackbarHelper.showError(this, "Camera not available. Try restarting the app.");
      session = null;
      return;
    }

    surfaceView.onResume();
    displayRotationHelper.onResume();
  }

  /** Live IQA: evaluate this frame, log it while recording, refresh the banner at ~5 Hz. */
  private void updateQuality(Frame frame, Camera camera) {
    final long iqaStartNs = System.nanoTime();
    final QualityMonitor.Result q = qualityMonitor.update(frame, camera, isRecording);
    q.iqaMs = (System.nanoTime() - iqaStartNs) / 1e6f;   // NFR2, logged in quality.csv as iqa_ms
    if (isRecording && captureLogger != null) {
      captureLogger.logQuality(q.csv(frame.getTimestamp()));
    }
    // short vibration when quality turns bad while recording (rate-limited), and again every 3 s while it stays
    // bad: one buzz was easy to miss on a long bad stretch (scan_3028a4de8fa0 was "bad" 93% of the time)
    long nowMs = System.currentTimeMillis();
    if (isRecording && q.level == QualityMonitor.Level.BAD
        && ((lastLevel != QualityMonitor.Level.BAD && nowMs - lastBuzzMs > 1500) || nowMs - lastBuzzMs > 3000)) {
      lastBuzzMs = nowMs;
      android.os.Vibrator vib = (android.os.Vibrator) getSystemService(VIBRATOR_SERVICE);
      if (vib != null && vib.hasVibrator()) {
        if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.O) {
          vib.vibrate(android.os.VibrationEffect.createOneShot(80, android.os.VibrationEffect.DEFAULT_AMPLITUDE));
        } else {
          vib.vibrate(80);
        }
      }
    }
    lastLevel = q.level;
    qualitySeverity = q.level.ordinal();
    long nowNs = System.nanoTime();
    if (nowNs - lastQualityUiNs < 200_000_000L) return;
    lastQualityUiNs = nowNs;
    final String coverage = isRecording ? qualityMonitor.coverageText() : null;
    runOnUiThread(() -> {
      if (qualityText != null) {
        int color = q.level == QualityMonitor.Level.GOOD ? 0xCC2E7D32
            : q.level == QualityMonitor.Level.WARN ? 0xCCF9A825 : 0xCCC62828;
        qualityText.setBackgroundColor(color);
        qualityText.setText(q.message);
      }
      if (coverageText != null && coverage != null) {
        coverageText.setText(coverage);
      }
    });
  }

  // Code Injection - BLAZING
  private void startRecording() {
    if (session == null) return;
    try {
      String timestamp = new java.text.SimpleDateFormat("yyyyMMdd_HHmmss", java.util.Locale.getDefault()).format(new java.util.Date());
      currentDatasetDir = new java.io.File(getExternalFilesDir(null), "Scan_" + timestamp);
      if (!currentDatasetDir.exists()) {
          currentDatasetDir.mkdirs();
      }

      java.io.File dest = new java.io.File(currentDatasetDir, "dataset.mp4");
      try {
        captureLogger = new CaptureLogger(currentDatasetDir);
        coverageMap.clear();
        coverageClear = true;
        captureLogger.setCoverage(coverageMap);
        captureLogger.writeCameraCharacteristics(this, session);
      } catch (java.io.IOException e) {
        Log.e(TAG, "Failed to open capture logs", e);
        return;
      }

      com.google.ar.core.RecordingConfig recordingConfig = new com.google.ar.core.RecordingConfig(session)
              .setMp4DatasetUri(android.net.Uri.fromFile(dest))
              .setAutoStopOnPause(true);

      session.startRecording(recordingConfig);
      qualityMonitor.resetSession();
      planner.reset();
      guidanceLatest.set(null);
      isRecording = true;
      BottomNav.setVisible(this, false);  // no tab switching mid-recording (leaving the screen stops it)
      if (coverageText != null) {
        coverageText.setVisibility(View.VISIBLE);
      }

      // START THE TIMER
      startTime = System.currentTimeMillis();
      timerHandler.postDelayed(timerRunnable, 0);

      // Update UI
      if (recordTimerText != null) {
        recordTimerText.setVisibility(View.VISIBLE);
      }
      if (recordToggleButton != null) {
        recordToggleButton.animate().scaleX(0.7f).scaleY(0.7f).setDuration(200).start();
        recordToggleButton.setBackgroundResource(R.drawable.bg_record_active);
      }
      Toast.makeText(this, "Recording Started", Toast.LENGTH_SHORT).show();
    } catch (com.google.ar.core.exceptions.RecordingFailedException e) {
      Log.e(TAG, "Failed to start recording", e);
      Toast.makeText(this, "Failed to start recording", Toast.LENGTH_SHORT).show();
    }
  }

  private void stopRecording() {
    if (session == null) return;
    try {
      isRecording = false;
      BottomNav.setVisible(this, true);
      session.stopRecording();
      if (captureLogger != null) {
        captureLogger.close();
        captureLogger = null;
      }
      final String verdict = qualityMonitor.verdict();
      final String summary = (verdict != null ? verdict + "\n\n" : "") + qualityMonitor.summary() + "\n"
          + coverageMap.summary();
      coverageClear = true;
      runOnUiThread(() -> {
        if (coverageOverlay != null) {
          coverageOverlay.setData(null);
        }
      });
      runOnUiThread(() -> {
        if (coverageText != null) {
          coverageText.setVisibility(View.GONE);
        }
        final String datasetPath = currentDatasetDir != null ? currentDatasetDir.getAbsolutePath() : null;
        new AlertDialog.Builder(this).setTitle(verdict != null ? "Record again?" : "Capture quality").setMessage(summary)
            .setPositiveButton("Upload & Process", (d, w) -> {
              if (datasetPath != null) {
                Intent intent = new Intent(CaptureActivity.this, ProcessingActivity.class);
                intent.putExtra("dataset_path", datasetPath);
                startActivity(intent);
              }
            })
            .setNeutralButton("Gallery", (d, w) -> {
              Intent intent = new Intent(CaptureActivity.this, GalleryActivity.class);
              startActivity(intent);
            })
            .setNegativeButton("Close", null).show();
      });

      // STOP THE TIMER AND RESET TEXT
      timerHandler.removeCallbacks(timerRunnable);
      if (recordTimerText != null) {
        recordTimerText.setVisibility(View.INVISIBLE);
        recordTimerText.setText("00:00");
      }

      // Update UI
      if (recordToggleButton != null) {
        recordToggleButton.animate().scaleX(1.0f).scaleY(1.0f).setDuration(200).start();
        recordToggleButton.setBackgroundResource(R.drawable.bg_record_ready);
      }
      Toast.makeText(this, "Recording Saved to Storage", Toast.LENGTH_LONG).show();
    } catch (Exception e) {
      Log.e(TAG, "Failed to stop recording", e);
    }
  }

  @Override
  public void onPause() {
    super.onPause();
    if (session != null) {
      // Note that the order matters - GLSurfaceView is paused first so that it does not try
      // to query the session. If Session is paused before GLSurfaceView, GLSurfaceView may
      // still call session.update() and get a SessionPausedException.
      displayRotationHelper.onPause();
      surfaceView.onPause();
      session.pause();
    }
  }

  @Override
  public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] results) {
    super.onRequestPermissionsResult(requestCode, permissions, results);
    if (!CameraPermissionHelper.hasCameraPermission(this)) {
      // Use toast instead of snackbar here since the activity will exit.
      Toast.makeText(this, "Camera permission is needed to run this application", Toast.LENGTH_LONG)
          .show();
      if (!CameraPermissionHelper.shouldShowRequestPermissionRationale(this)) {
        // Permission denied with checking "Do not ask again".
        CameraPermissionHelper.launchPermissionSettings(this);
      }
      finish();
    }
  }

  @Override
  public void onWindowFocusChanged(boolean hasFocus) {
    super.onWindowFocusChanged(hasFocus);
    FullScreenHelper.setFullScreenOnWindowFocusChanged(this, hasFocus);
  }

  @Override
  public void onSurfaceCreated(SampleRender render) {
    // Prepare the rendering objects. This involves reading shaders and 3D model files, so may throw
    // an IOException.
    try {
      planeRenderer = new PlaneRenderer(render);
      backgroundRenderer = new BackgroundRenderer(render);
      // Point cloud
      pointCloudShader =
          Shader.createFromAssets(
                  render,
                  "shaders/point_cloud.vert",
                  "shaders/point_cloud.frag",
                  /* defines= */ null)
              .setVec4(
                  "u_Color", new float[] {31.0f / 255.0f, 188.0f / 255.0f, 210.0f / 255.0f, 1.0f})
              .setFloat("u_PointSize", 5.0f)
              // same threshold CaptureLogger uses for points.csv
              .setFloat("u_MinConfidence", 0.3f);
      // four entries per vertex: X, Y, Z, confidence
      pointCloudVertexBuffer =
          new VertexBuffer(render, /* numberOfEntriesPerVertex= */ 4, /* entries= */ null);
      final VertexBuffer[] pointCloudVertexBuffers = {pointCloudVertexBuffer};
      pointCloudMesh =
          new Mesh(
              render, Mesh.PrimitiveMode.POINTS, /* indexBuffer= */ null, pointCloudVertexBuffers);

      // Coverage dots: one mesh per colour, drawn over the camera image without depth test.
      coverageShader =
          Shader.createFromAssets(
                  render, "shaders/point_cloud.vert", "shaders/coverage_point.frag", /* defines= */ null)
              .setDepthTest(false)
              .setDepthWrite(false)
              .setBlend(Shader.BlendFactor.SRC_ALPHA, Shader.BlendFactor.ONE_MINUS_SRC_ALPHA)
              .setFloat("u_PointSize", 14.0f)
              .setFloat("u_MinConfidence", 0.0f);
      for (int k = 0; k < 3; k++) {
        coverageBuffers[k] = new VertexBuffer(render, /* numberOfEntriesPerVertex= */ 3, /* entries= */ null);
        coverageMeshes[k] =
            new Mesh(render, Mesh.PrimitiveMode.POINTS, /* indexBuffer= */ null,
                new VertexBuffer[] {coverageBuffers[k]});
        coverageCounts[k] = 0;
      }

    } catch (IOException e) {
      Log.e(TAG, "Failed to read a required asset file", e);
      messageSnackbarHelper.showError(this, "Failed to read a required asset file: " + e);
    }
  }

  @Override
  public void onSurfaceChanged(SampleRender render, int width, int height) {
    displayRotationHelper.onSurfaceChanged(width, height);
    if (pointCloudShader != null) {
      // was a fixed 5 px: barely visible on a 1080 x 2400 phone screen
      pointCloudShader.setFloat("u_PointSize", Math.max(6f, Math.min(width, height) / 120f));
    }
    if (coverageShader != null) {
      // same dot size the Canvas overlay used (radius width / 160)
      coverageShader.setFloat("u_PointSize", Math.max(6f, Math.min(width, height) / 80f));
    }
  }

  /** GL thread: replace the coverage dot buffers with a new snapshot (null = clear). */
  private void uploadCoverage(CoverageMap.Projection p) {
    int[] cnt = new int[3];
    int n = p == null ? 0 : p.n;
    for (int i = 0; i < n; i++) cnt[coverageColorIndex(p.colors[i])]++;
    java.nio.FloatBuffer[] fb = new java.nio.FloatBuffer[3];
    for (int k = 0; k < 3; k++) {
      if (cnt[k] > 0) {
        fb[k] = ByteBuffer.allocateDirect(cnt[k] * 3 * 4).order(java.nio.ByteOrder.nativeOrder()).asFloatBuffer();
      }
    }
    for (int i = 0; i < n; i++) {
      java.nio.FloatBuffer b = fb[coverageColorIndex(p.colors[i])];
      b.put(p.world[3 * i]).put(p.world[3 * i + 1]).put(p.world[3 * i + 2]);
    }
    for (int k = 0; k < 3; k++) {
      if (fb[k] != null) fb[k].rewind();
      coverageBuffers[k].set(fb[k]);
      coverageCounts[k] = cnt[k];
    }
  }

  private static int coverageColorIndex(int color) {
    return color == CoverageMap.GREEN ? 2 : (color == CoverageMap.YELLOW ? 1 : 0);
  }

  /** GL thread, while recording: refresh the visible voxel set in the background, draw the dots every frame. */
  private void drawCoverage(SampleRender render, Camera camera) {
    if (coverageShader == null) return;
    if (coverageClear) {
      coverageClear = false;
      coveragePending.set(null);
      uploadCoverage(null);
    }
    CoverageMap.Projection p = coveragePending.getAndSet(null);
    if (p != null) uploadCoverage(p);
    // A paused camera has a frozen pose: dots drawn with it would not match the image.
    if (camera.getTrackingState() != TrackingState.TRACKING) return;
    Matrix.multiplyMM(coverageMvp, 0, projectionMatrix, 0, viewMatrix, 0);
    if (System.nanoTime() - lastCoverageNs > 200_000_000L && coverageBusy.compareAndSet(false, true)) {
      lastCoverageNs = System.nanoTime();
      final float[] mvp = coverageMvp.clone();
      final float[] cam = camera.getPose().getTranslation();
      final float[] view = viewMatrix.clone();   // display-oriented: rows = camera axes in the world
      final float nowS = (System.nanoTime() - guidanceT0) / 1e9f;
      final int severity = qualitySeverity;
      try {
        coverageExec.execute(() -> {
          try {
            coveragePending.set(coverageMap.project(mvp, cam));
            if (com.buildscan3d.app.guidance.GuidanceConfig.GUIDANCE_ENABLED) {
              float[] fwd = {-view[2], -view[6], -view[10]};
              float[] up = {view[1], view[5], view[9]};
              guidanceLatest.set(planner.tick(nowS, cam, fwd, up, true, severity, coverageMap));
            }
          } catch (RuntimeException e) {
            Log.e(TAG, "Capture guidance tick failed", e);   // guidance must never stop the coverage dots
          } finally {
            coverageBusy.set(false);
          }
        });
      } catch (java.util.concurrent.RejectedExecutionException e) {
        coverageBusy.set(false);
      }
    }
    coverageShader.setMat4("u_ModelViewProjection", coverageMvp);
    for (int k = 0; k < 3; k++) {
      if (coverageCounts[k] == 0) continue;
      coverageShader.setVec4("u_Color", COVERAGE_COLORS[k]);
      render.draw(coverageMeshes[k], coverageShader);
    }
  }

  @Override
  public void onDrawFrame(SampleRender render) {
    if (session == null) {
      return;
    }

    // Texture names should only be set once on a GL thread unless they change. This is done during
    // onDrawFrame rather than onSurfaceCreated since the session is not guaranteed to have been
    // initialized during the execution of onSurfaceCreated.
    if (!hasSetTextureNames) {
      session.setCameraTextureNames(
              new int[] {backgroundRenderer.getCameraColorTexture().getTextureId()});
      hasSetTextureNames = true;
    }

    if (!hasUpdatedCameraInfo) {
      try {
        CameraConfig activeConfig = session.getCameraConfig();
        if (activeConfig != null) {
          android.util.Size size = activeConfig.getImageSize();
          android.util.Range<Integer> fpsRange = activeConfig.getFpsRange();
          int fps = fpsRange.getUpper();
          String infoStr = String.format(java.util.Locale.US, "%dx%d @ %d FPS", size.getWidth(), size.getHeight(), fps);
          runOnUiThread(() -> {
            if (cameraInfoText != null) {
              cameraInfoText.setText(infoStr);
            }
          });
          hasUpdatedCameraInfo = true;
        }
      } catch (Exception e) {
        Log.e(TAG, "Error updating camera info text", e);
      }
    }

    // -- Update per-frame state

    // Notify ARCore session that the view size changed so that the perspective matrix and
    // the video background can be properly adjusted.
    displayRotationHelper.updateSessionIfNeeded(session);

    // Obtain the current frame from the AR Session. When the configuration is set to
    // UpdateMode.BLOCKING (it is by default), this will throttle the rendering to the
    // camera framerate.
    Frame frame;
    try {
      frame = session.update();
    } catch (CameraNotAvailableException e) {
      Log.e(TAG, "Camera not available during onDrawFrame", e);
      messageSnackbarHelper.showError(this, "Camera not available. Try restarting the app.");
      return;
    } catch (Exception e) {
      Log.e(TAG, "Exception during session.update()", e);
      return;
    }
    Camera camera = frame.getCamera();

    // Code Injection - BLAZING
    // --- START POSE DUMP --- (buffered, written off the GL thread by CaptureLogger)
    if (isRecording && captureLogger != null) {
      captureLogger.onFrame(session, frame, camera);
    }
    updateQuality(frame, camera);
    // --- END POSE DUMP ---

    // Update BackgroundRenderer state to match the depth settings.
    try {
      backgroundRenderer.setUseDepthVisualization(
              render, depthSettings.depthColorVisualizationEnabled());
      backgroundRenderer.setUseOcclusion(render, depthSettings.useDepthForOcclusion());
    } catch (IOException e) {
      Log.e(TAG, "Failed to read a required asset file", e);
      messageSnackbarHelper.showError(this, "Failed to read a required asset file: " + e);
      return;
    }
    // BackgroundRenderer.updateDisplayGeometry must be called every frame to update the coordinates
    // used to draw the background camera image.
    backgroundRenderer.updateDisplayGeometry(frame);

    // Draw camera feed before the recording early-return so the screen stays live
    if (frame.getTimestamp() != 0) {
      backgroundRenderer.drawBackground(render);
    }

    // During recording, skip demo rendering (planes, objects, lighting) to save GPU for capture
    if (isRecording) {
      camera.getProjectionMatrix(projectionMatrix, 0, Z_NEAR, Z_FAR);
      camera.getViewMatrix(viewMatrix, 0);
      drawCoverage(render, camera);
      try (PointCloud pointCloud = frame.acquirePointCloud()) {
        if (pointCloud.getTimestamp() > lastPointCloudTimestamp) {
          lastPointCloudTimestamp = pointCloud.getTimestamp();
          if (camera.getTrackingState() == TrackingState.TRACKING) {
            featureMap.update(pointCloud);       // keep the preview map growing while recording
          }
          if (captureLogger != null) {
            captureLogger.onPointCloud(pointCloud);
          }
        }
      }
      return;
    }

    if (camera.getTrackingState() == TrackingState.TRACKING
            && (depthSettings.useDepthForOcclusion()
            || depthSettings.depthColorVisualizationEnabled())) {
      try (Image depthImage = frame.acquireDepthImage16Bits()) {
        backgroundRenderer.updateCameraDepthTexture(depthImage);
      } catch (NotYetAvailableException e) {
        // This normally means that depth data is not available yet. This is normal so we will not
        // spam the logcat with this.
      }
    }

    // Keep the screen unlocked while tracking, but allow it to lock when tracking stops.
    trackingStateHelper.updateKeepScreenOnFlag(camera.getTrackingState());

    // Tracking messages are shown only in the quality banner at the top (QualityMonitor); the sample's bottom
    // snackbar repeated them and covered the bottom navigation (removed 2026-11-12).

    // If not tracking, don't draw 3D objects.
    if (camera.getTrackingState() == TrackingState.PAUSED) {
      return;
    }

    // -- Draw non-occluded virtual objects (planes, point cloud)

    // Get projection matrix.
    camera.getProjectionMatrix(projectionMatrix, 0, Z_NEAR, Z_FAR);

    // Get camera matrix and draw.
    camera.getViewMatrix(viewMatrix, 0);

    // Live coverage overlay (~5 Hz while recording)
    if (isRecording && coverageOverlay != null && System.nanoTime() - lastCoverageNs > 500_000_000L) {
      lastCoverageNs = System.nanoTime();
      Matrix.multiplyMM(coverageMvp, 0, projectionMatrix, 0, viewMatrix, 0);
      final CoverageMap.Projection proj = coverageMap.project(coverageMvp, camera.getPose().getTranslation());
      runOnUiThread(() -> coverageOverlay.setData(proj));
    }

    // Code Injection - BLAZING
    // Visualize tracked points.
    // Use try-with-resources to automatically release the point cloud.
    if (featureMapClear) {
      featureMapClear = false;
      featureMap.clear();
    }
    try (PointCloud pointCloud = frame.acquirePointCloud()) {
      if (pointCloud.getTimestamp() > lastPointCloudTimestamp) {
        featureMap.update(pointCloud);
        lastPointCloudTimestamp = pointCloud.getTimestamp();

        // --- START POINT CLOUD DUMP ---
        if (isRecording && captureLogger != null) {
          captureLogger.onPointCloud(pointCloud);
        }
        // --- END POINT CLOUD DUMP ---
      }

      java.nio.FloatBuffer settled = featureMap.takeIfChanged();
      if (settled != null) {
        pointCloudVertexBuffer.set(settled);
      }
      Matrix.multiplyMM(modelViewProjectionMatrix, 0, projectionMatrix, 0, viewMatrix, 0);
      pointCloudShader.setMat4("u_ModelViewProjection", modelViewProjectionMatrix);
      render.draw(pointCloudMesh, pointCloudShader);
    }

    // Visualize planes.
    planeRenderer.drawPlanes(
            render,
            session.getAllTrackables(Plane.class),
            camera.getDisplayOrientedPose(),
            projectionMatrix);

  }

  /** Shows checkboxes to the user to facilitate toggling of depth-based effects. */
  private void launchDepthSettingsMenuDialog() {
    // Retrieves the current settings to show in the checkboxes.
    resetSettingsMenuDialogCheckboxes();

    // Shows the dialog to the user.
    Resources resources = getResources();
    if (session.isDepthModeSupported(Config.DepthMode.AUTOMATIC)) {
      // With depth support, the user can select visualization options.
      new AlertDialog.Builder(this)
          .setTitle(R.string.options_title_with_depth)
          .setMultiChoiceItems(
              resources.getStringArray(R.array.depth_options_array),
              depthSettingsMenuDialogCheckboxes,
              (DialogInterface dialog, int which, boolean isChecked) ->
                  depthSettingsMenuDialogCheckboxes[which] = isChecked)
          .setPositiveButton(
              R.string.done,
              (DialogInterface dialogInterface, int which) -> applySettingsMenuDialogCheckboxes())
          .setNegativeButton(
              android.R.string.cancel,
              (DialogInterface dialog, int which) -> resetSettingsMenuDialogCheckboxes())
          .show();
    } else {
      // Without depth support, no settings are available.
      new AlertDialog.Builder(this)
          .setTitle(R.string.options_title_without_depth)
          .setPositiveButton(
              R.string.done,
              (DialogInterface dialogInterface, int which) -> applySettingsMenuDialogCheckboxes())
          .show();
    }
  }

  private void applySettingsMenuDialogCheckboxes() {
    depthSettings.setUseDepthForOcclusion(depthSettingsMenuDialogCheckboxes[0]);
    depthSettings.setDepthColorVisualizationEnabled(depthSettingsMenuDialogCheckboxes[1]);
    configureSession();
  }

  private void resetSettingsMenuDialogCheckboxes() {
    depthSettingsMenuDialogCheckboxes[0] = depthSettings.useDepthForOcclusion();
    depthSettingsMenuDialogCheckboxes[1] = depthSettings.depthColorVisualizationEnabled();
  }

  /** Checks if we detected at least one plane. */
  private boolean hasTrackingPlane() {
    for (Plane plane : session.getAllTrackables(Plane.class)) {
      if (plane.getTrackingState() == TrackingState.TRACKING) {
        return true;
      }
    }
    return false;
  }

  /** Configures the session with feature settings. */
  private void configureSession() {
    Config config = session.getConfig();
    // walls need VERTICAL plane finding; ARCore's default config only looks for horizontal planes
    config.setPlaneFindingMode(Config.PlaneFindingMode.HORIZONTAL_AND_VERTICAL);
    // Environmental-HDR light estimation only lights the demo pawn but runs every frame (GPU/CPU load and heat
    // on long captures, which add to dropped camera frames). The capture tool does not need it.
    config.setLightEstimationMode(Config.LightEstimationMode.DISABLED);
    if (session.isDepthModeSupported(Config.DepthMode.AUTOMATIC)) {
      config.setDepthMode(Config.DepthMode.AUTOMATIC);
    } else {
      config.setDepthMode(Config.DepthMode.DISABLED);
    }
    config.setInstantPlacementMode(InstantPlacementMode.DISABLED);
    session.configure(config);
  }
}
