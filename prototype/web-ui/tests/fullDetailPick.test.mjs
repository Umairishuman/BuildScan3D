// node --test prototype/web-ui/tests/fullDetailPick.test.mjs   (Node 22.6+ strips the types of the .ts files themselves)
import test from "node:test";
import assert from "node:assert/strict";
import { hasFullDetail, withFullDetail } from "../src/components/Viewer3D/fullDetailPick.ts";
import { parseLodConfig, meshLodOptions } from "../src/components/Viewer3D/lodConfig.ts";

// a stand-in for a Spark SplatMesh that draws `drawn` LoD splats and holds `full` full-detail splats
const mesh = ({ lod = true, drawn = 1000, full = 5000, key = "packedSplats", paged = false, ri } = {}) => ({
  context: { enableLod: { value: lod }, numSplats: { value: drawn } },
  [key]: { getNumSplats: () => full },
  paged: paged ? {} : undefined,
  raycastIndices: ri,
});

test("during the call a LoD mesh reads its full-detail splats, afterwards everything is as before", () => {
  const ri = { numSplats: 25000, indices: new Uint32Array(1) };
  const m = mesh({ ri });
  let seen;
  const out = withFullDetail([m], () => {
    seen = { lod: m.context.enableLod.value, n: m.context.numSplats.value, ri: m.raycastIndices };
    return 42;
  });
  assert.equal(out, 42);
  assert.deepEqual(seen, { lod: false, n: 5000, ri: undefined });
  assert.equal(m.context.enableLod.value, true);
  assert.equal(m.context.numSplats.value, 1000);
  assert.equal(m.raycastIndices, ri);
});

test("it is restored when the raycast throws", () => {
  const m = mesh();
  assert.throws(() => withFullDetail([m], () => { throw new Error("boom"); }), /boom/);
  assert.equal(m.context.enableLod.value, true);
  assert.equal(m.context.numSplats.value, 1000);
});

test("extSplats meshes work the same way", () => {
  const m = mesh({ key: "extSplats", full: 777 });
  withFullDetail([m], () => assert.equal(m.context.numSplats.value, 777));
  assert.equal(m.context.numSplats.value, 1000);
});

test("meshes without full-detail splats, paged meshes and meshes not drawn with LoD are left alone", () => {
  const dropped = mesh({ full: 0 });                 // Spark dropped them (no nonLod)
  const paged = mesh({ paged: true });               // a prebuilt .rad
  const plain = mesh({ lod: false, drawn: 5000 });   // LoD off for this mesh (small scan under ?lod=auto)
  const bare = {};                                    // not a splat mesh at all (e.g. the surface mesh)
  for (const m of [dropped, paged, plain, bare]) assert.equal(hasFullDetail(m), false);
  withFullDetail([dropped, paged, plain, bare], () => {
    assert.equal(dropped.context.enableLod.value, true);
    assert.equal(paged.context.enableLod.value, true);
    assert.equal(plain.context.numSplats.value, 5000);
  });
});

test("only the LoD meshes in the list are switched", () => {
  const a = mesh({ full: 10 }), b = mesh({ lod: false }), c = mesh({ full: 30 });
  withFullDetail([a, b, c], () => {
    assert.deepEqual([a.context.enableLod.value, b.context.enableLod.value, c.context.enableLod.value], [false, false, false]);
    assert.deepEqual([a.context.numSplats.value, c.context.numSplats.value], [10, 30]);
  });
  assert.deepEqual([a.context.enableLod.value, b.context.enableLod.value, c.context.enableLod.value], [true, false, true]);
});

test("?lodPick: full is the default and asks Spark to keep the full-detail splats; drawn does not", () => {
  assert.equal(parseLodConfig("lod=auto").pick, "full");
  assert.equal(parseLodConfig("lod=auto&lodPick=drawn").pick, "drawn");
  assert.equal(parseLodConfig("lod=auto&lodPick=nonsense").pick, "full");
  assert.deepEqual(meshLodOptions(parseLodConfig("lod=auto")), { lod: true, nonLod: true });
  assert.deepEqual(meshLodOptions(parseLodConfig("lod=quality")), { lod: "quality", nonLod: true });
  assert.deepEqual(meshLodOptions(parseLodConfig("lod=on&lodPick=drawn")), { lod: true });
});
