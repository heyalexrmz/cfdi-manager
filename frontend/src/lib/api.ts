const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface Company {
  id: number;
  name: string;
  rfc: string;
  is_active: boolean;
  schedule_config: Record<string, unknown> | null;
  created_at: string;
  updated_at: string;
}

export interface CompanyListResponse {
  companies: Company[];
  total: number;
  page: number;
  per_page: number;
}

export interface CreateCompanyInput {
  name: string;
  rfc: string;
  ciec: string;
}

export interface UpdateCompanyInput {
  name?: string;
  rfc?: string;
}

class ApiClient {
  private token: string | null = null;

  setToken(token: string | null) {
    this.token = token;
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const headers: HeadersInit = {
      "Content-Type": "application/json",
      ...options.headers,
    };

    if (this.token) {
      (headers as Record<string, string>)["Authorization"] =
        `Bearer ${this.token}`;
    }

    const response = await fetch(`${API_URL}${endpoint}`, {
      ...options,
      headers,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({}));
      throw new Error(error.detail || `HTTP error: ${response.status}`);
    }

    if (response.status === 204) {
      return undefined as T;
    }

    return response.json();
  }

  // Companies
  async listCompanies(
    page = 1,
    perPage = 20,
    search?: string
  ): Promise<CompanyListResponse> {
    const params = new URLSearchParams({
      page: page.toString(),
      per_page: perPage.toString(),
    });
    if (search) {
      params.set("search", search);
    }
    return this.request<CompanyListResponse>(
      `/api/companies?${params.toString()}`
    );
  }

  async getCompany(id: number): Promise<Company> {
    return this.request<Company>(`/api/companies/${id}`);
  }

  async createCompany(data: CreateCompanyInput): Promise<Company> {
    return this.request<Company>("/api/companies", {
      method: "POST",
      body: JSON.stringify(data),
    });
  }

  async updateCompany(id: number, data: UpdateCompanyInput): Promise<Company> {
    return this.request<Company>(`/api/companies/${id}`, {
      method: "PUT",
      body: JSON.stringify(data),
    });
  }

  async updateCredentials(id: number, ciec: string): Promise<Company> {
    return this.request<Company>(`/api/companies/${id}/credentials`, {
      method: "PUT",
      body: JSON.stringify({ ciec }),
    });
  }

  async deleteCompany(id: number): Promise<void> {
    return this.request<void>(`/api/companies/${id}`, {
      method: "DELETE",
    });
  }
}

export const apiClient = new ApiClient();
