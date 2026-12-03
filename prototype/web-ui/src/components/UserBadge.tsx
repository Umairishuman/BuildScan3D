"use client";

import React from "react";
import { LogOut } from "lucide-react";
import { signOut, useSession } from "@/lib/useSession";

/** The signed-in account (initials, e-mail, role) and the Sign out button; shown in the top bars. */
export const UserBadge: React.FC<{ avatarClass?: string }> = ({ avatarClass = "w-8 h-8" }) => {
  const { session } = useSession();
  const initials = (session?.email ?? "?").slice(0, 2).toUpperCase();
  return (
    <div className="flex items-center gap-2.5 pl-1">
      <div
        className={`${avatarClass} rounded-full bg-gradient-to-tr from-blue-600 to-indigo-600 flex items-center justify-center text-white font-bold text-xs shadow-sm`}
        aria-hidden
      >
        {initials}
      </div>
      <div className="text-left hidden md:block leading-tight max-w-[11rem]">
        <div className="text-xs font-bold text-[#0f172a] truncate" title={session?.email}>
          {session?.email ?? "Signed in"}
        </div>
        <div className="text-[10px] text-[#64748b] capitalize">{session?.role ?? ""}</div>
      </div>
      <button
        onClick={() => void signOut()}
        title="Sign out"
        aria-label="Sign out"
        className="p-2 rounded-xl text-[#64748b] hover:text-[#0f172a] hover:bg-slate-100 transition-colors cursor-pointer"
      >
        <LogOut className="w-4 h-4" />
      </button>
    </div>
  );
};
