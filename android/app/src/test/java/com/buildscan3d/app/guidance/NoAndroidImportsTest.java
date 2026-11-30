package com.buildscan3d.app.guidance;

import static org.junit.Assert.assertTrue;
import static org.junit.Assert.fail;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import org.junit.Test;

/** The guidance package must stay plain Java (no Android, no ARCore), so it can be unit-tested on any JVM. */
public class NoAndroidImportsTest {
  private static File packageDir() {
    String rel = "src/main/java/com/buildscan3d/app/guidance";
    for (String base : new String[] {"", "app/", "android/app/"}) {
      File d = new File(base + rel);
      if (d.isDirectory()) return d;
    }
    fail("guidance sources not found from " + new File("").getAbsolutePath());
    return null;
  }

  @Test
  public void noAndroidOrArcoreImports() throws Exception {
    File[] files = packageDir().listFiles((d, name) -> name.endsWith(".java"));
    assertTrue(files != null && files.length >= 10);
    for (File f : files) {
      String src = new String(Files.readAllBytes(f.toPath()), StandardCharsets.UTF_8);
      for (String bad : new String[] {"import android.", "import androidx.", "import com.google.ar.",
          "import static android."}) {
        assertTrue(f.getName() + " must not use " + bad, !src.contains(bad));
      }
    }
  }
}
