package com.buildscan3d.app.guidance;

/**
 * Turns the per-frame quality stream into what the quality card shows, rate-limited so it does not flicker
 * (plan 4.9): a worse state shows after 2 (BAD) or 3 (WARN) refreshes in a row, a message stays at least 2 s, and
 * a better state must hold 1.5 s first. Call it at the card's refresh rate (~5 Hz) from one thread.
 */
public final class QualityFeedback {
  public static final int GOOD = 0, WARN = 1, BAD = 2;

  /** What the card shows (immutable). */
  public static final class Card {
    public final QualityReason reason;
    /** GOOD, WARN or BAD (same order as QualityMonitor.Level). */
    public final int severity;

    Card(QualityReason reason, int severity) {
      this.reason = reason;
      this.severity = severity;
    }

    public String title() {
      return reason.title;
    }

    public String fix() {
      return reason.fix;
    }
  }

  private final Debouncer<Card> deb = new Debouncer<>();

  public void reset() {
    deb.reset();
  }

  /** Offer this refresh's reason and severity; returns the card to show (never null). */
  public Card update(QualityReason reason, int severity, float nowS) {
    QualityReason r = reason == null ? QualityReason.OK : reason;
    int sev = Math.max(GOOD, Math.min(BAD, severity));
    Card c = new Card(r, sev);
    return deb.offer(c, r.ordinal() * 4 + sev, sev,
        sev == BAD ? GuidanceConfig.ENTER_TICKS_BAD : GuidanceConfig.ENTER_TICKS, nowS);
  }
}
