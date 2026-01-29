"use client";

import { useAuth } from "@clerk/nextjs";
import { useEffect, useMemo } from "react";
import { apiClient } from "@/lib/api";

export function useApi() {
  const { getToken } = useAuth();

  useEffect(() => {
    const updateToken = async () => {
      const token = await getToken();
      apiClient.setToken(token);
    };
    updateToken();
  }, [getToken]);

  return useMemo(() => apiClient, []);
}
