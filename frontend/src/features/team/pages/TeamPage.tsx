import { useMemo, useState } from 'react';
import { useAuth } from '../../auth/context/useAuth';
import {
  Users,
  Search,
  RefreshCw,
  UserCheck,
  UserX,
  ShieldCheck,
  UserPlus,
  X,
  Copy,
  Check,
} from 'lucide-react';

import { useTeam } from '../hooks/useTeam';
import {
  inviteMember,
  updateTeamMember,
} from '../services/teamService';
import type {
  InvitationResponse,
  TeamRole,
} from '../types/team';

import '../styles/team.css';

export default function TeamPage() {
  const { members, isLoading, error, refresh } = useTeam();
  const { user } = useAuth();
  const isAdmin = user?.role === 'admin';

  const [search, setSearch] = useState('');
  const [roleFilter, setRoleFilter] = useState('ALL');

  const [showInvite, setShowInvite] = useState(false);
  const [email, setEmail] = useState('');
  const [isInviting, setIsInviting] = useState(false);
  const [invitation, setInvitation] =
    useState<InvitationResponse | null>(null);

  const [updatingMember, setUpdatingMember] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [actionSuccess, setActionSuccess] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  const filteredMembers = useMemo(() => {
    const query = search.trim().toLowerCase();

    return members.filter((member) => {
      const matchesSearch =
        !query ||
        member.full_name.toLowerCase().includes(query) ||
        member.email.toLowerCase().includes(query);

      const matchesRole =
        roleFilter === 'ALL' || member.role === roleFilter;

      return matchesSearch && matchesRole;
    });
  }, [members, search, roleFilter]);

  const activeCount = members.filter((member) => member.is_active).length;
  const adminCount = members.filter(
    (member) => member.role === 'admin',
  ).length;

  async function handleInvite(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    setIsInviting(true);
    setActionError(null);
    setActionSuccess(null);
    setInvitation(null);

    try {
      const result = await inviteMember({
        email: email.trim().toLowerCase(),
      });

      setInvitation(result);
      setEmail('');
      setActionSuccess('Invitation created successfully.');
      await refresh();
    } catch {
      setActionError('Unable to create invitation. The email may already be registered or invited.');
    } finally {
      setIsInviting(false);
    }
  }

  async function handleToggleStatus(
    memberId: string,
    currentStatus: boolean,
  ) {
    const action = currentStatus ? 'deactivate' : 'activate';

    if (!window.confirm(`Are you sure you want to ${action} this member?`)) {
      return;
    }

    setUpdatingMember(memberId);
    setActionError(null);
    setActionSuccess(null);

    try {
      await updateTeamMember(memberId, {
        is_active: !currentStatus,
      });

      setActionSuccess(`Team member ${action}d successfully.`);
      await refresh();
    } catch {
      setActionError(`Unable to ${action} this team member.`);
    } finally {
      setUpdatingMember(null);
    }
  }

  const invitationLink = invitation?.invitation_token
    ? `${window.location.origin}/accept-invitation?token=${encodeURIComponent(invitation.invitation_token)}`
    : '';

  async function copyInvitationLink() {
    if (!invitationLink) return;

    try {
      await navigator.clipboard.writeText(invitationLink);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 2000);
    } catch {
      setActionError('Unable to copy invitation link.');
    }
  }

  function formatRole(role: TeamRole) {
    return role === 'admin' ? 'Admin' : 'Member';
  }

  return (
    <div className="team-page">
      <header className="team-page-header">
        <div>
          <span className="page-eyebrow">ORGANIZATION</span>
          <h1>Team members</h1>
          <p>Manage the people who have access to your workspace.</p>
        </div>

        <div className="team-header-actions">
          <button
            type="button"
            className="team-refresh-button"
            onClick={() => void refresh()}
            disabled={isLoading}
          >
            <RefreshCw size={16} />
            Refresh
          </button>

          {isAdmin && (
            <button
              type="button"
              className="team-invite-button"
              onClick={() => {
                setShowInvite(true);
                setInvitation(null);
                setActionError(null);
                setActionSuccess(null);
              }}
            >
              <UserPlus size={16} />
              Invite member
            </button>
          )}
        </div>
      </header>

      <section className="team-stats">
        <article className="team-stat-card">
          <div className="team-stat-icon">
            <Users size={20} />
          </div>
          <div>
            <span>Total members</span>
            <strong>{members.length}</strong>
          </div>
        </article>

        <article className="team-stat-card">
          <div className="team-stat-icon">
            <UserCheck size={20} />
          </div>
          <div>
            <span>Active members</span>
            <strong>{activeCount}</strong>
          </div>
        </article>

        <article className="team-stat-card">
          <div className="team-stat-icon">
            <ShieldCheck size={20} />
          </div>
          <div>
            <span>Administrators</span>
            <strong>{adminCount}</strong>
          </div>
        </article>
      </section>

      {(actionError || actionSuccess) && (
        <div
          className={actionError ? 'team-error' : 'team-success'}
          role="status"
        >
          {actionError || actionSuccess}
        </div>
      )}

      {showInvite && (
        <section className="team-invite-panel">
          <div className="team-invite-heading">
            <div>
              <h2>Invite a team member</h2>
              <p>Send an invitation to join your organization.</p>
            </div>

            <button
              type="button"
              onClick={() => setShowInvite(false)}
              aria-label="Close invitation form"
            >
              <X size={19} />
            </button>
          </div>

          {!invitation ? (
            <form onSubmit={(event) => void handleInvite(event)}>
              <label htmlFor="invite-email">Email address</label>

              <div className="team-invite-form">
                <input
                  id="invite-email"
                  type="email"
                  required
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  placeholder="name@company.com"
                />

                <button type="submit" disabled={isInviting}>
                  {isInviting ? 'Sending...' : 'Send invitation'}
                </button>
              </div>
            </form>
          ) : (
            <div className="team-invitation-result">
              <h3>Invitation created</h3>
              <p>
                Invitation for <strong>{invitation.email}</strong> created.
              </p>
              <p>
                Expires: {new Date(invitation.expires_at).toLocaleString()}
              </p>

              {invitationLink ? (
                <div className="team-token-box">
                  <code>{invitationLink}</code>

                  <button
                    type="button"
                    onClick={() => void copyInvitationLink()}
                  >
                    {copied ? <Check size={16} /> : <Copy size={16} />}
                    {copied ? 'Copied' : 'Copy invitation link'}
                  </button>
                </div>
              ) : (
                <p>
                  The invitation was created, but no invitation link was returned.
                </p>
              )}

              <button
                type="button"
                className="team-invite-button"
                onClick={() => {
                  setInvitation(null);
                  setShowInvite(false);
                }}
              >
                Done
              </button>
            </div>
          )}
        </section>
      )}

      <section className="team-content">
        <div className="team-toolbar">
          <div className="team-search">
            <Search size={17} />
            <input
              type="search"
              placeholder="Search by name or email..."
              value={search}
              onChange={(event) => setSearch(event.target.value)}
            />
          </div>

          <select
            value={roleFilter}
            onChange={(event) => setRoleFilter(event.target.value)}
            aria-label="Filter by role"
          >
            <option value="ALL">All roles</option>
            <option value="admin">Admin</option>
            <option value="member">Member</option>
          </select>
        </div>

        {error && (
          <div className="team-error" role="alert">
            {error}
            <button type="button" onClick={() => void refresh()}>
              Retry
            </button>
          </div>
        )}

        {isLoading ? (
          <div className="team-empty">Loading team members...</div>
        ) : filteredMembers.length === 0 ? (
          <div className="team-empty">
            <Users size={28} />
            <h3>No team members found</h3>
            <p>Try changing your search or filters.</p>
          </div>
        ) : (
          <div className="team-table-wrapper">
            <table className="team-table">
              <thead>
                <tr>
                  <th>Member</th>
                  <th>Role</th>
                  <th>Status</th>
                  <th>Joined</th>
                  <th>Actions</th>
                </tr>
              </thead>

              <tbody>
                {filteredMembers.map((member) => (
                  <tr key={member.id}>
                    <td>
                      <div className="team-member-cell">
                        <div className="team-avatar">
                          {member.full_name
                            .split(' ')
                            .map((part) => part[0])
                            .join('')
                            .slice(0, 2)
                            .toUpperCase()}
                        </div>

                        <div>
                          <strong>{member.full_name}</strong>
                          <span>{member.email}</span>
                        </div>
                      </div>
                    </td>

                    <td>
                      <span
                        className={`team-role role-${member.role.toLowerCase()}`}
                      >
                        {formatRole(member.role)}
                      </span>
                    </td>

                    <td>
                      <span
                        className={`team-status ${
                          member.is_active ? 'active' : 'inactive'
                        }`}
                      >
                        {member.is_active ? (
                          <UserCheck size={14} />
                        ) : (
                          <UserX size={14} />
                        )}
                        {member.is_active ? 'Active' : 'Inactive'}
                      </span>
                    </td>

                    <td>
                      {new Date(member.created_at).toLocaleDateString()}
                    </td>

                    <td>
                      {member.role === 'admin' || !isAdmin ? (
                        <span className="team-protected-label">
                          {member.role === 'admin' ? 'Protected' : 'Admin only'}
                        </span>
                      ) : (
                        <button
                          type="button"
                          className={`team-member-action ${
                            member.is_active ? 'deactivate' : 'activate'
                          }`}
                          disabled={updatingMember === member.id}
                          onClick={() =>
                            void handleToggleStatus(
                              member.id,
                              member.is_active,
                            )
                          }
                        >
                          {updatingMember === member.id
                            ? 'Updating...'
                            : member.is_active
                              ? 'Deactivate'
                              : 'Activate'}
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}