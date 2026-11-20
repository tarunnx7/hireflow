import { useCallback, useEffect, useState } from 'react';
import { getTeamMembers } from '../services/teamService';
import type { TeamMember } from '../types/team';

export function useTeam() {
  const [members, setMembers] = useState<TeamMember[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchMembers = useCallback(async () => {
    setIsLoading(true);
    setError(null);

    try {
      const data = await getTeamMembers();
      setMembers(data);
    } catch {
      setError('Unable to load team members.');
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    void fetchMembers();
  }, [fetchMembers]);

  return {
    members,
    isLoading,
    error,
    refresh: fetchMembers,
  };
}