package com.buildscan3d.app.guidance;

/** Receives voxel states: packed key (VoxelKey), 16-bit direction mask, hit count. */
public interface VoxelSink {
  void accept(long key, int mask, int hits);
}
