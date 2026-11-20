import { useCallback, useEffect, useState } from 'react';
import { UserPlus, Users, Check, LoaderCircle } from 'lucide-react';

import {
  assignInterviewers,
  getInterviewers,
} from '../services/interviewerAssignmentService';

import {
  getTeamMembers,
  type TeamMember,
} from '../services/interviewerTeamService';

import type { InterviewerAssignment } from '../types/interviewerAssignment';

interface Props {
  interviewId: string;
}

export default function InterviewerAssignmentPanel({
  interviewId,
}: Props) {
  const [members, setMembers] = useState<TeamMember[]>([]);
  const [assignments, setAssignments] = useState<InterviewerAssignment[]>([]);
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  const loadData = useCallback(async () => {
    try {
      setError(null);

      const [team, assigned] = await Promise.all([
        getTeamMembers(),
        getInterviewers(interviewId),
      ]);

      const activeMembers = team.filter((member) => member.is_active);

      setMembers(activeMembers);
      setAssignments(assigned);
      setSelectedIds(assigned.map((item) => item.user_id));
    } catch {
      setError('Unable to load interviewer information.');
    } finally {
      setLoading(false);
    }
  }, [interviewId]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const toggleMember = (id: string) => {
    setSelectedIds((current) =>
      current.includes(id)
        ? current.filter((item) => item !== id)
        : [...current, id],
    );

    setSuccess(false);
  };

  const handleSave = async () => {
    try {
      setSaving(true);
      setError(null);
      setSuccess(false);

      const updated = await assignInterviewers(
        interviewId,
        selectedIds,
      );

      setAssignments(updated);
      setSelectedIds(updated.map((item) => item.user_id));
      setSuccess(true);
    } catch {
      setError('Unable to save interviewer assignments.');
    } finally {
      setSaving(false);
    }
  };

  const assignedCount = assignments.length;

  if (loading) {
    return (
      <div className="assignment-loading">
        <LoaderCircle size={18} />
        Loading interviewers...
      </div>
    );
  }

  return (
    <section className="interviewer-assignment-panel">
      <div className="assignment-heading">
        <div>
          <h3>
            <Users size={19} />
            Interviewers
          </h3>

          <p>
            Assign team members to evaluate this interview.
          </p>
        </div>

        <span className="assignment-count">
          {assignedCount} assigned
        </span>
      </div>

      {error && <div className="assignment-error">{error}</div>}

      <div className="assignment-member-list">
        {members.length === 0 && (
          <p className="assignment-empty">
            No active team members found.
          </p>
        )}

        {members.map((member) => {
          const selected = selectedIds.includes(member.id);

          return (
            <button
              type="button"
              key={member.id}
              className={`assignment-member ${
                selected ? 'selected' : ''
              }`}
              onClick={() => toggleMember(member.id)}
            >
              <div className="assignment-member-avatar">
                {member.full_name
                  .split(' ')
                  .map((part) => part[0])
                  .join('')
                  .slice(0, 2)
                  .toUpperCase()}
              </div>

              <div className="assignment-member-info">
                <strong>{member.full_name}</strong>
                <span>{member.email}</span>
              </div>

              <div className="assignment-member-check">
                {selected ? <Check size={17} /> : <UserPlus size={17} />}
              </div>
            </button>
          );
        })}
      </div>

      <div className="assignment-footer">
        {success && (
          <span className="assignment-success">
            Assignments saved.
          </span>
        )}

        <button
          type="button"
          className="assignment-save-button"
          disabled={saving}
          onClick={() => void handleSave()}
        >
          {saving ? 'Saving...' : 'Save assignments'}
        </button>
      </div>
    </section>
  );
}