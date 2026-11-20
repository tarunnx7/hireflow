export interface Organization {
  id: string;
  name: string;
  slug: string;
  website: string | null;
  description: string | null;
  logo_url: string | null;
  location: string | null;
}

export interface OrganizationUpdate {
  name?: string;
  website?: string | null;
  description?: string | null;
  logo_url?: string | null;
  location?: string | null;
}

export interface UserProfile {
  id: string;
  full_name: string;
  email: string;
  role: string;
  organization_id: string;
}