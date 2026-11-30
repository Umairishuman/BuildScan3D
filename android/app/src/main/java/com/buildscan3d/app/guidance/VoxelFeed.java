package com.buildscan3d.app.guidance;

/**
 * Source of voxel changes for the planner (CoverageMap implements it). drainChanges hands every voxel that changed
 * since the last call to the sink (or, after an overflow, every voxel) and forgets them.
 */
public interface VoxelFeed {
  void drainChanges(VoxelSink sink);
}
