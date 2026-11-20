import { useEffect, useState } from 'react';
import {
  Building2,
  UserRound,
  Save,
  Loader2,
  RefreshCw,
} from 'lucide-react';

import {
  getOrganization,
  getUserProfile,
  updateOrganization,
} from '../services/settingsService';

import type {
  Organization,
  OrganizationUpdate,
  UserProfile,
} from '../types/settings';

import '../styles/settings.css';

function SettingsPage() {
  const [organization, setOrganization] =
    useState<Organization | null>(null);

  const [profile, setProfile] =
    useState<UserProfile | null>(null);

  const [form, setForm] = useState<OrganizationUpdate>({
    name: '',
    website: '',
    description: '',
    logo_url: '',
    location: '',
  });

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const fetchSettings = async () => {
    try {
      setLoading(true);
      setError('');

      const [organizationData, profileData] =
        await Promise.all([
          getOrganization(),
          getUserProfile(),
        ]);

      setOrganization(organizationData);
      setProfile(profileData);

      setForm({
        name: organizationData.name,
        website: organizationData.website ?? '',
        description: organizationData.description ?? '',
        logo_url: organizationData.logo_url ?? '',
        location: organizationData.location ?? '',
      });
    } catch {
      setError('Unable to load settings. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void fetchSettings();
  }, []);

  const handleChange = (
    field: keyof OrganizationUpdate,
    value: string,
  ) => {
    setForm((current) => ({
      ...current,
      [field]: value,
    }));

    setSuccess('');
  };

  const handleSave = async (
    event: React.FormEvent<HTMLFormElement>,
  ) => {
    event.preventDefault();

    if (!form.name?.trim()) {
      setError('Organization name is required.');
      return;
    }

    try {
      setSaving(true);
      setError('');
      setSuccess('');

      const payload: OrganizationUpdate = {
        name: form.name.trim(),
        website: form.website?.trim() || null,
        description: form.description?.trim() || null,
        logo_url: form.logo_url?.trim() || null,
        location: form.location?.trim() || null,
      };

      const updatedOrganization =
        await updateOrganization(payload);

      setOrganization(updatedOrganization);

      setForm({
        name: updatedOrganization.name,
        website: updatedOrganization.website ?? '',
        description: updatedOrganization.description ?? '',
        logo_url: updatedOrganization.logo_url ?? '',
        location: updatedOrganization.location ?? '',
      });

      setSuccess('Organization settings saved successfully.');
    } catch {
      setError(
        'Unable to save organization settings. Check the entered URLs and try again.',
      );
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="settings-loading">
        <Loader2 size={24} className="settings-spinner" />
        <span>Loading settings...</span>
      </div>
    );
  }

  if (!organization || !profile) {
    return (
      <div className="settings-page">
        <div className="settings-alert error">
          {error || 'Settings could not be loaded.'}
        </div>

        <button
          className="settings-secondary-button"
          onClick={() => void fetchSettings()}
        >
          <RefreshCw size={16} />
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="settings-page">
      <div className="settings-header">
        <div>
          <h1>Settings</h1>
          <p>
            Manage your organization details and account information.
          </p>
        </div>
      </div>

      {error && (
        <div className="settings-alert error">
          {error}
        </div>
      )}

      {success && (
        <div className="settings-alert success">
          {success}
        </div>
      )}

      <div className="settings-section">
        <div className="settings-section-heading">
          <div className="settings-section-icon">
            <Building2 size={20} />
          </div>

          <div>
            <h2>Organization Details</h2>
            <p>Update your organization's public information.</p>
          </div>
        </div>

        <form onSubmit={handleSave}>
          <div className="settings-form-grid">
            <div className="settings-field">
              <label htmlFor="organization-name">
                Organization Name *
              </label>

              <input
                id="organization-name"
                type="text"
                value={form.name ?? ''}
                onChange={(event) =>
                  handleChange('name', event.target.value)
                }
                minLength={2}
                maxLength={120}
                required
                placeholder="Organization name"
              />
            </div>

            <div className="settings-field">
              <label htmlFor="organization-location">
                Location
              </label>

              <input
                id="organization-location"
                type="text"
                value={form.location ?? ''}
                onChange={(event) =>
                  handleChange('location', event.target.value)
                }
                maxLength={150}
                placeholder="e.g. New Delhi, India"
              />
            </div>

            <div className="settings-field">
              <label htmlFor="organization-website">
                Website
              </label>

              <input
                id="organization-website"
                type="url"
                value={form.website ?? ''}
                onChange={(event) =>
                  handleChange('website', event.target.value)
                }
                placeholder="https://example.com"
              />
            </div>

            <div className="settings-field">
              <label htmlFor="organization-logo">
                Logo URL
              </label>

              <input
                id="organization-logo"
                type="url"
                value={form.logo_url ?? ''}
                onChange={(event) =>
                  handleChange('logo_url', event.target.value)
                }
                placeholder="https://example.com/logo.png"
              />
            </div>

            <div className="settings-field full-width">
              <label htmlFor="organization-description">
                Description
              </label>

              <textarea
                id="organization-description"
                value={form.description ?? ''}
                onChange={(event) =>
                  handleChange('description', event.target.value)
                }
                maxLength={2000}
                rows={5}
                placeholder="Tell candidates about your organization..."
              />

              <span className="settings-character-count">
                {(form.description ?? '').length}/2000
              </span>
            </div>
          </div>

          <div className="settings-readonly-grid">
            <div className="settings-readonly-item">
              <span>Organization ID</span>
              <strong>{organization.id}</strong>
            </div>

            <div className="settings-readonly-item">
              <span>Organization Slug</span>
              <strong>{organization.slug}</strong>
            </div>
          </div>

          <div className="settings-form-footer">
            <button
              type="submit"
              className="settings-primary-button"
              disabled={saving}
            >
              {saving ? (
                <>
                  <Loader2
                    size={16}
                    className="settings-spinner"
                  />
                  Saving...
                </>
              ) : (
                <>
                  <Save size={16} />
                  Save Changes
                </>
              )}
            </button>
          </div>
        </form>
      </div>

      <div className="settings-section">
        <div className="settings-section-heading">
          <div className="settings-section-icon">
            <UserRound size={20} />
          </div>

          <div>
            <h2>Account Information</h2>
            <p>Your current account details.</p>
          </div>
        </div>

        <div className="settings-form-grid">
          <div className="settings-field">
            <label>Full Name</label>
            <input
              value={profile.full_name}
              readOnly
            />
          </div>

          <div className="settings-field">
            <label>Email Address</label>
            <input
              value={profile.email}
              readOnly
            />
          </div>

          <div className="settings-field">
            <label>Role</label>
            <input
              value={profile.role}
              readOnly
            />
          </div>

          <div className="settings-field">
            <label>Account ID</label>
            <input
              value={profile.id}
              readOnly
            />
          </div>

          <div className="settings-field full-width">
            <label>Organization ID</label>
            <input
              value={profile.organization_id}
              readOnly
            />
          </div>
        </div>

        <p className="settings-account-note">
          Account information is read-only. Profile editing is not
          currently supported by the backend API.
        </p>
      </div>
    </div>
  );
}

export default SettingsPage;