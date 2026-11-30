package com.buildscan3d.app;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Matrix;
import android.graphics.Paint;
import android.graphics.Path;
import android.util.AttributeSet;
import android.view.View;
import androidx.core.content.ContextCompat;
import com.buildscan3d.app.guidance.MiniMap;

/**
 * Top-down mini-map of the room being recorded (D-107, plan 6.1), drawn from the planner's MiniMap snapshot.
 * Fixed to the room, not rotating: the direction the person faced when the recording started points up. Shows
 * the floor cells seen, walls (amber = seen from fewer than 3 directions, green = covered), objects, the path
 * walked, the next target and the phone (triangle pointing where it faces). UI thread only; setMap() at most at
 * the planner's ~5 Hz.
 */
public class MiniMapView extends View {
  /** Smallest area shown (m), so the first steps are not drawn huge. */
  private static final float MIN_SPAN_M = 4f;

  private final Paint fill = new Paint();
  private final Paint line = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint dot = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Matrix world = new Matrix();
  private final Matrix rot = new Matrix();
  private final float[] one = new float[2];
  private float[] pathBuf = new float[0];
  private final Path path = new Path();
  private final Path tri = new Path();
  private final float[] pts = new float[8];
  private final float dp;
  private final int cFloor, cObject, cWall, cWallCovered, cPath, cMe, cTarget, cEdge;
  private MiniMap map;

  public MiniMapView(Context context) {
    this(context, null);
  }

  public MiniMapView(Context context, AttributeSet attrs) {
    super(context, attrs);
    dp = context.getResources().getDisplayMetrics().density;
    cFloor = ContextCompat.getColor(context, R.color.bs_primary_soft);
    cObject = ContextCompat.getColor(context, R.color.bs_border);
    cWall = ContextCompat.getColor(context, R.color.bs_warn);
    cWallCovered = ContextCompat.getColor(context, R.color.bs_good);
    cPath = ContextCompat.getColor(context, R.color.bs_primary);
    cMe = ContextCompat.getColor(context, R.color.bs_primary_dark);
    cTarget = ContextCompat.getColor(context, R.color.bs_primary);
    cEdge = ContextCompat.getColor(context, R.color.bs_card);
    fill.setStyle(Paint.Style.FILL);
    line.setStyle(Paint.Style.STROKE);
    line.setStrokeJoin(Paint.Join.ROUND);
    line.setStrokeCap(Paint.Cap.ROUND);
  }

  /** null clears the map. */
  public void setMap(MiniMap m) {
    map = m;
    invalidate();
  }

  @Override
  protected void onDraw(Canvas canvas) {
    super.onDraw(canvas);
    MiniMap m = map;
    if (m == null || m.w <= 0 || m.h <= 0) return;
    float vw = getWidth(), vh = getHeight();
    float pad = 6 * dp;
    if (vw <= 2 * pad || vh <= 2 * pad) return;

    // World (x, z) -> screen: rotate so the start heading points up, scale to fit, centre on the crop.
    // Bearing 0 = -Z and positive toward +X, so with no rotation -Z is up and +X is right on the screen.
    float rotDeg = -(float) Math.toDegrees(m.startHeadingRad);
    float x0 = m.originX, z0 = m.originZ, x1 = x0 + m.w * m.cell, z1 = z0 + m.h * m.cell;
    float cx = 0.5f * (x0 + x1), cz = 0.5f * (z0 + z1);
    rot.setRotate(rotDeg);
    pts[0] = x0 - cx; pts[1] = z0 - cz; pts[2] = x1 - cx; pts[3] = z0 - cz;
    pts[4] = x1 - cx; pts[5] = z1 - cz; pts[6] = x0 - cx; pts[7] = z1 - cz;
    rot.mapPoints(pts);
    float ex = 0, ez = 0;
    for (int k = 0; k < 4; k++) {
      ex = Math.max(ex, Math.abs(pts[2 * k]));
      ez = Math.max(ez, Math.abs(pts[2 * k + 1]));
    }
    float spanX = Math.max(2 * ex, MIN_SPAN_M), spanZ = Math.max(2 * ez, MIN_SPAN_M);
    float s = Math.min((vw - 2 * pad) / spanX, (vh - 2 * pad) / spanZ);
    world.setTranslate(-cx, -cz);
    world.postRotate(rotDeg);
    world.postScale(s, s);
    world.postTranslate(vw / 2, vh / 2);

    // Cells, drawn in world units through the matrix (fills only, so the scale does not matter).
    canvas.save();
    canvas.concat(world);
    float c = m.cell, grow = 0.5f / s;   // half a pixel of overlap so no seams show between cells
    for (int j = 0; j < m.h; j++) {
      for (int i = 0; i < m.w; i++) {
        byte k = m.kind(i, j);
        int col;
        if (k == MiniMap.FLOOR) col = cFloor;
        else if (k == MiniMap.OBJECT) col = cObject;
        else if (k == MiniMap.WALL) col = cWall;
        else if (k == MiniMap.WALL_COVERED) col = cWallCovered;
        else continue;
        fill.setColor(col);
        float l = x0 + i * c, t = z0 + j * c;
        canvas.drawRect(l - grow, t - grow, l + c + grow, t + c + grow, fill);
      }
    }
    canvas.restore();

    // Path walked: thin line in screen space.
    float[] p = m.path;
    if (p != null && p.length >= 4) {
      if (pathBuf.length < p.length) pathBuf = new float[p.length];
      float[] sp = pathBuf;
      world.mapPoints(sp, 0, p, 0, p.length / 2);
      path.reset();
      path.moveTo(sp[0], sp[1]);
      for (int k = 2; k + 1 < p.length; k += 2) path.lineTo(sp[k], sp[k + 1]);
      line.setColor(cPath);
      line.setAlpha(170);
      line.setStrokeWidth(1.5f * dp);
      canvas.drawPath(path, line);
    }

    // Next target: ring.
    if (!Float.isNaN(m.targetX) && !Float.isNaN(m.targetZ)) {
      float[] tp = one;
      tp[0] = m.targetX;
      tp[1] = m.targetZ;
      world.mapPoints(tp);
      line.setColor(cTarget);
      line.setAlpha(255);
      line.setStrokeWidth(2 * dp);
      canvas.drawCircle(tp[0], tp[1], 5 * dp, line);
      dot.setColor(cTarget);
      canvas.drawCircle(tp[0], tp[1], 1.5f * dp, dot);
    }

    // The phone: triangle pointing where it faces, with a white edge so it reads on any cell colour.
    float[] me = one;
    me[0] = m.camX;
    me[1] = m.camZ;
    world.mapPoints(me);
    float a = (float) Math.toDegrees(m.camHeadingRad) + rotDeg;
    float r = 7 * dp;
    tri.reset();
    tri.moveTo(0, -r);
    tri.lineTo(0.7f * r, 0.75f * r);
    tri.lineTo(0, 0.4f * r);
    tri.lineTo(-0.7f * r, 0.75f * r);
    tri.close();
    canvas.save();
    canvas.translate(me[0], me[1]);
    canvas.rotate(a);
    dot.setColor(cMe);
    canvas.drawPath(tri, dot);
    line.setColor(cEdge);
    line.setAlpha(255);
    line.setStrokeWidth(1.2f * dp);
    canvas.drawPath(tri, line);
    canvas.restore();
  }
}
