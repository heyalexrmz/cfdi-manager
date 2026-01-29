"use client";

import { useEffect, useState } from "react";
import { useRouter, useParams } from "next/navigation";
import { useApi } from "@/hooks/useApi";
import type { Company } from "@/lib/api";

export default function CompanyDetailPage() {
  const router = useRouter();
  const params = useParams();
  const api = useApi();
  const [company, setCompany] = useState<Company | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [deleting, setDeleting] = useState(false);

  const companyId = Number(params.id);

  useEffect(() => {
    const fetchCompany = async () => {
      try {
        setLoading(true);
        const data = await api.getCompany(companyId);
        setCompany(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Error loading company");
      } finally {
        setLoading(false);
      }
    };

    fetchCompany();
  }, [api, companyId]);

  const handleDelete = async () => {
    if (!confirm("¿Estás seguro de eliminar esta empresa?")) return;

    try {
      setDeleting(true);
      await api.deleteCompany(companyId);
      router.push("/dashboard/companies");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error deleting company");
      setDeleting(false);
    }
  };

  if (loading) {
    return <div className="text-center py-8 text-gray-500">Cargando...</div>;
  }

  if (error) {
    return <div className="text-center py-8 text-red-500">{error}</div>;
  }

  if (!company) {
    return <div className="text-center py-8 text-gray-500">No encontrada</div>;
  }

  return (
    <div className="max-w-2xl">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">
          {company.name}
        </h1>
        <div className="flex gap-2">
          <button
            onClick={() => router.push(`/dashboard/companies/${company.id}/edit`)}
            className="bg-gray-200 hover:bg-gray-300 dark:bg-gray-700 dark:hover:bg-gray-600 text-gray-700 dark:text-gray-200 px-4 py-2 rounded-lg text-sm font-medium"
          >
            Editar
          </button>
          <button
            onClick={handleDelete}
            disabled={deleting}
            className="bg-red-600 hover:bg-red-700 disabled:bg-red-400 text-white px-4 py-2 rounded-lg text-sm font-medium"
          >
            {deleting ? "Eliminando..." : "Eliminar"}
          </button>
        </div>
      </div>

      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6 space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-500 dark:text-gray-400">
            RFC
          </label>
          <p className="text-lg text-gray-900 dark:text-white">{company.rfc}</p>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-500 dark:text-gray-400">
            Estado
          </label>
          <span
            className={`inline-block px-2 py-1 text-xs font-medium rounded-full ${
              company.is_active
                ? "bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200"
                : "bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200"
            }`}
          >
            {company.is_active ? "Activa" : "Inactiva"}
          </span>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-500 dark:text-gray-400">
            Creada
          </label>
          <p className="text-gray-900 dark:text-white">
            {new Date(company.created_at).toLocaleDateString("es-MX", {
              year: "numeric",
              month: "long",
              day: "numeric",
              hour: "2-digit",
              minute: "2-digit",
            })}
          </p>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-500 dark:text-gray-400">
            Última Actualización
          </label>
          <p className="text-gray-900 dark:text-white">
            {new Date(company.updated_at).toLocaleDateString("es-MX", {
              year: "numeric",
              month: "long",
              day: "numeric",
              hour: "2-digit",
              minute: "2-digit",
            })}
          </p>
        </div>
      </div>
    </div>
  );
}
