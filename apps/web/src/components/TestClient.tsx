"use client";

import { useEffect, useState } from "react";

export default function TestClient() {
  const [mounted, setMounted] = useState(false);
  
  useEffect(() => {
    console.log('[TestClient] Mount effect running');
    setMounted(true);
    document.title = 'TEST CLIENT MOUNTED';
  }, []);
  
  if (!mounted) {
    return <div>TestClient: Hydrating...</div>;
  }
  
  return <div>TestClient: MOUNTED!</div>;
}