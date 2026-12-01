"use client";

import React, { useState } from "react";
import Image from "next/image";
import { Box } from "lucide-react";

/**
 * A project's card picture. If the image cannot be loaded (the file is not on this server, e.g. a thumbnail that
 * was never committed), a plain placeholder is shown instead of the browser's broken-image alt text.
 */
export function ScanThumbnail({ src, alt, className }: { src: string; alt: string; className?: string }) {
  const [failed, setFailed] = useState(false);
  if (failed || !src) {
    return (
      <div role="img" aria-label={alt} className="absolute inset-0 flex items-center justify-center bg-slate-100 text-slate-300">
        <Box className="w-10 h-10" strokeWidth={1.25} />
      </div>
    );
  }
  return (
    <Image
      src={src}
      alt={alt}
      unoptimized={/^https?:/.test(src)} // published plan.png in R2 (D-076): no remote image config
      fill
      className={className}
      onError={() => setFailed(true)}
    />
  );
}
