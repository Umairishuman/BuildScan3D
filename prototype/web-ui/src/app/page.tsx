"use client";

import React, { useState } from "react";
import Image from "next/image";
import { Mail, Lock, Eye, EyeOff, ShieldCheck } from "lucide-react";

export default function LoginPage() {
  // Testing convenience: NEXT_PUBLIC_LOGIN_PREFILL_EMAIL / _PASSWORD (from .env.local, never from the repo) fill the form.
  // They are public build-time values: leave them unset on any deployed site. Unset = empty form.
  const [email, setEmail] = useState(process.env.NEXT_PUBLIC_LOGIN_PREFILL_EMAIL ?? "");
  const [password, setPassword] = useState(process.env.NEXT_PUBLIC_LOGIN_PREFILL_PASSWORD ?? "");
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSignIn = async (e: React.FormEvent) => {
    e.preventDefault();
    if (isLoading) return;
    setIsLoading(true);
    setError(null);
    try {
      // `?next=` is only a hint: the server checks it again and only ever answers with a path on this site
      const next = new URLSearchParams(window.location.search).get("next");
      const res = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password, next }),
      });
      const data = (await res.json().catch(() => ({}))) as { redirect?: string; error?: string };
      if (res.ok && typeof data.redirect === "string") {
        window.location.assign(data.redirect); // full load: the new cookie goes with the request
        return;
      }
      setPassword("");
      setError(
        data.error ??
          (res.status === 429 ? "Too many failed attempts. Try again later." : "Sign-in failed. Try again."),
      );
    } catch {
      setError("Could not reach the server. Check your connection and try again.");
    }
    setIsLoading(false);
  };

  return (
    <div className="min-h-screen w-full flex flex-col md:flex-row bg-white overflow-hidden">
      {/* LEFT COLUMN: Full-Bleed Architectural 3D Graphic Panel */}
      <div className="relative w-full md:w-[48%] lg:w-[46%] bg-[#eff6fd] min-h-[380px] md:min-h-screen flex flex-col justify-between overflow-hidden select-none border-r border-[#e2edf8]">
        {/* Full-bleed Background 3D BIM Graphic */}
        <div className="absolute inset-0 w-full h-full pointer-events-none">
          <Image
            src="/images/login-left-panel-new.png"
            alt="3D Spatial BIM Scan"
            fill
            className="object-cover object-center scale-105 md:scale-100"
            priority
            sizes="(max-width: 768px) 100vw, 50vw"
          />
          {/* Subtle top & bottom gradient overlays */}
          <div className="absolute inset-x-0 top-0 h-32 bg-gradient-to-b from-[#eff6fd]/90 via-[#eff6fd]/40 to-transparent" />
          <div className="absolute inset-x-0 bottom-0 h-24 bg-gradient-to-t from-[#eff6fd]/90 via-[#eff6fd]/40 to-transparent" />
        </div>

        {/* Top Text Overlay */}
        <div className="relative z-10 p-8 md:p-12 space-y-1">
          <h2 className="text-base md:text-lg font-bold text-[#1e293b] tracking-tight">
            Real sites. 3D truth.
          </h2>
          <p className="text-xs md:text-sm text-[#64748b] font-medium">
            Verify. Measure. Build better.
          </p>
        </div>

        {/* Bottom Text Overlay */}
        <div className="relative z-10 p-8 md:p-12">
          <p className="text-xs text-[#64748b] font-medium">
            Powered by spatial data. Built for construction.
          </p>
        </div>
      </div>

      {/* RIGHT COLUMN: Clean Enterprise Authentication Form */}
      <div className="flex-1 flex flex-col items-center justify-center p-6 sm:p-10 md:p-16 bg-white min-h-screen">
        <div className="w-full max-w-[380px] flex flex-col items-center">
          {/* Official Brand Logo + Name Lockup */}
          <div className="flex flex-col items-center text-center mb-8">
            <div className="flex items-center justify-center gap-3 mb-2">
              <div className="relative w-11 h-11 shrink-0">
                <Image
                  src="/images/logo-new-removebg-preview.png"
                  alt="BuildScan 3D Logo"
                  fill
                  className="object-contain"
                  priority
                />
              </div>
              <div className="flex items-center gap-2">
                <span className="text-2xl font-black text-[#0f172a] tracking-tight">
                  BuildScan
                </span>
                <span className="text-sm font-black px-2 py-0.5 rounded-lg bg-blue-50 text-[#2563eb] border border-blue-100">
                  3D
                </span>
              </div>
            </div>
            <p className="text-xs text-[#64748b] font-medium">
              Construction Spatial Intelligence Platform
            </p>
          </div>

          {/* Form */}
          <form onSubmit={handleSignIn} className="w-full space-y-4">
            {/* Email Field */}
            <div className="relative flex items-center border border-[#e2e8f0] rounded-xl px-3.5 py-3 bg-white focus-within:border-[#2563eb] focus-within:ring-2 focus-within:ring-[#2563eb]/10 transition-all shadow-[0_1px_2px_rgba(0,0,0,0.02)]">
              <Mail className="w-4 h-4 text-[#64748b] mr-3 shrink-0" />
              <input
                type="email"
                autoComplete="username"
                autoFocus
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@company.com"
                className="w-full text-xs sm:text-sm text-[#0f172a] placeholder-[#94a3b8] bg-transparent focus:outline-none"
                required
              />
            </div>

            {/* Password Field */}
            <div className="relative flex items-center border border-[#e2e8f0] rounded-xl px-3.5 py-3 bg-white focus-within:border-[#2563eb] focus-within:ring-2 focus-within:ring-[#2563eb]/10 transition-all shadow-[0_1px_2px_rgba(0,0,0,0.02)]">
              <Lock className="w-4 h-4 text-[#64748b] mr-3 shrink-0" />
              <input
                type={showPassword ? "text" : "password"}
                autoComplete="current-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••••••"
                className="w-full text-xs sm:text-sm text-[#0f172a] placeholder-[#94a3b8] bg-transparent focus:outline-none font-mono"
                required
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="text-[#64748b] hover:text-[#0f172a] ml-2 shrink-0 transition-colors cursor-pointer"
                title={showPassword ? "Hide password" : "Show password"}
              >
                {showPassword ? (
                  <EyeOff className="w-4 h-4" />
                ) : (
                  <Eye className="w-4 h-4" />
                )}
              </button>
            </div>

            {error && (
              <div role="alert" className="text-xs font-medium text-red-700 bg-red-50 border border-red-200 rounded-xl px-3 py-2">
                {error}
              </div>
            )}

            {/* Submit Button */}
            <button
              type="submit"
              disabled={isLoading}
              className="w-full py-3 px-4 rounded-xl bg-[#2563eb] hover:bg-[#1d4ed8] active:bg-[#1e40af] text-white font-medium text-xs sm:text-sm shadow-sm transition-all flex items-center justify-center gap-2 cursor-pointer mt-5"
            >
              {isLoading ? (
                <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              ) : (
                "Sign In"
              )}
            </button>

            {/* Forgot password link */}
            <div className="text-center pt-1">
              <button
                type="button"
                onClick={() => alert("Accounts are issued by the project team. Ask them to reset your password.")}
                className="text-xs text-[#2563eb] hover:text-[#1d4ed8] hover:underline font-medium transition-colors cursor-pointer"
              >
                Forgot password?
              </button>
            </div>
          </form>

          {/* Honest status instead of compliance badges this prototype does not have (security framework, docs/SECURITY.md) */}
          <div className="w-full mt-12 pt-4">
            <div
              role="note"
              className="flex items-start gap-2 py-2.5 px-3 rounded-xl border border-[#e2e8f0] bg-white text-[12px] leading-relaxed text-[#475569] shadow-[0_1px_2px_rgba(0,0,0,0.02)]"
            >
              <ShieldCheck className="w-4 h-4 mt-0.5 shrink-0 text-[#64748b]" />
              <span>
                Accounts are issued by the project team. Scan files published to the online storage can still be
                opened by anyone who has a file&apos;s exact address.
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
