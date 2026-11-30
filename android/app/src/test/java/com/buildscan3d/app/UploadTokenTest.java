package com.buildscan3d.app;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertSame;

import okhttp3.Request;
import org.junit.Test;

/** Upload token header (D-111): sent only when a token is set; empty keeps the request exactly as before. */
public class UploadTokenTest {
  private static Request req() {
    return new Request.Builder().url("http://127.0.0.1:8000/upload").header("Accept", "application/json").build();
  }

  @Test
  public void headerNameMatchesTheServer() {
    assertEquals("X-BuildScan-Token", UploadToken.HEADER);   // server/main.py TOKEN_HEADER
  }

  @Test
  public void emptyTokenSendsNoHeaderAndLeavesTheRequestAlone() {
    Request r = req();
    assertSame(r, UploadToken.apply(r, ""));
    assertSame(r, UploadToken.apply(r, null));
    assertSame(r, UploadToken.apply(r, "   \n"));
    assertNull(UploadToken.apply(r, "").header(UploadToken.HEADER));
  }

  @Test
  public void tokenIsSentTrimmed() {
    Request out = UploadToken.apply(req(), "  s3cret-token\n");
    assertEquals("s3cret-token", out.header(UploadToken.HEADER));
    assertEquals("application/json", out.header("Accept"));
    assertEquals(req().url(), out.url());
  }

  @Test
  public void tokenReplacesAnEarlierHeader() {
    Request withOld = req().newBuilder().header(UploadToken.HEADER, "old").build();
    Request out = UploadToken.apply(withOld, "new");
    assertEquals(1, out.headers(UploadToken.HEADER).size());
    assertEquals("new", out.header(UploadToken.HEADER));
  }

  @Test
  public void cleanRemovesLineBreaks() {
    assertEquals("abc", UploadToken.clean(" a\r\nbc "));
    assertEquals("", UploadToken.clean(null));
  }
}
