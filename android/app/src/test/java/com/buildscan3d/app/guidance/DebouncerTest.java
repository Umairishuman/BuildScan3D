package com.buildscan3d.app.guidance;

import static org.junit.Assert.assertEquals;

import org.junit.Test;

/** Rate limiting of on-screen messages (plan 4.9). Time steps of 0.2 s, like the ~5 Hz refresh. */
public class DebouncerTest {
  private static float t(int i) {
    return i * 0.2f;
  }

  @Test
  public void firstMessageShowsAtOnce() {
    Debouncer<String> d = new Debouncer<>();
    assertEquals("A", d.offer("A", 1, 1, 3, 0f));
  }

  @Test
  public void alternatingMessagesDoNotFlicker() {
    Debouncer<String> d = new Debouncer<>();
    d.offer("A", 1, 1, 3, 0f);
    for (int i = 1; i <= 40; i++) {
      String v = i % 2 == 0 ? "A" : "B";
      assertEquals("A", d.offer(v, i % 2 == 0 ? 1 : 2, 1, 3, t(i)));
    }
  }

  @Test
  public void sameRankWaitsForTheMinimumShowTime() {
    Debouncer<String> d = new Debouncer<>();
    d.offer("A", 1, 1, 3, 0f);
    for (int i = 1; i <= 9; i++) assertEquals("tick " + i, "A", d.offer("B", 2, 1, 3, t(i)));
    assertEquals("B", d.offer("B", 2, 1, 3, t(10)));      // 2 s after A appeared
  }

  @Test
  public void higherRankReplacesAfterItsTicks() {
    Debouncer<String> d = new Debouncer<>();
    d.offer("walk", 1, 1, 3, 0f);
    assertEquals("walk", d.offer("spin", 2, 3, 3, t(1)));
    assertEquals("walk", d.offer("spin", 2, 3, 3, t(2)));
    assertEquals("spin", d.offer("spin", 2, 3, 3, t(3)));
  }

  @Test
  public void lowerRankMustHoldBeforeItReplaces() {
    Debouncer<String> d = new Debouncer<>();
    d.offer("spin", 2, 3, 3, 0f);
    for (int i = 1; i <= 9; i++) assertEquals("tick " + i, "spin", d.offer("walk", 1, 1, 3, t(i)));
    assertEquals("walk", d.offer("walk", 1, 1, 3, t(10)));
  }

  @Test
  public void sameMessageUpdatesInPlace() {
    Debouncer<String> d = new Debouncer<>();
    d.offer("Walk to the wall · 2 m", 7, 1, 3, 0f);
    assertEquals("Walk to the wall · 1.5 m", d.offer("Walk to the wall · 1.5 m", 7, 1, 3, t(1)));
  }

  @Test
  public void interruptedCandidateStartsCountingAgain() {
    Debouncer<String> d = new Debouncer<>();
    d.offer("A", 1, 1, 3, 0f);
    d.offer("C", 3, 5, 3, t(1));
    d.offer("C", 3, 5, 3, t(2));
    d.offer("A", 1, 1, 3, t(3));                            // A again: C's count is reset
    assertEquals("A", d.offer("C", 3, 5, 3, t(4)));
    assertEquals("A", d.offer("C", 3, 5, 3, t(5)));
    assertEquals("C", d.offer("C", 3, 5, 3, t(6)));
  }
}
