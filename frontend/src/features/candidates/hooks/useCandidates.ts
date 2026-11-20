import { useCallback, useEffect, useState } from 'react';

import { getCandidates } from '../services/candidateService';

import type {
  Candidate,
  CandidateFilters,
} from '../types/candidate';

export function useCandidates() {
  const [candidates, setCandidates] = useState<Candidate[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [search, setSearch] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadCandidates = useCallback(
    async (filters: CandidateFilters) => {
      setIsLoading(true);
      setError(null);

      try {
        const response = await getCandidates(filters);

        setCandidates(response.items);
        setTotal(response.total);
        setPage(response.page);
        setTotalPages(response.total_pages);
      } catch {
        setError('Unable to load candidates.');
      } finally {
        setIsLoading(false);
      }
    },
    [],
  );

  useEffect(() => {
    let active = true;

    const filters: CandidateFilters = {
      page,
      page_size: 10,
      ...(search ? { search } : {}),
    };

    getCandidates(filters)
      .then((response) => {
        if (!active) return;

        setCandidates(response.items);
        setTotal(response.total);
        setTotalPages(response.total_pages);
        setError(null);
      })
      .catch(() => {
        if (active) setError('Unable to load candidates.');
      })
      .finally(() => {
        if (active) setIsLoading(false);
      });

    return () => {
      active = false;
    };
  }, [page, search]);

  return {
    candidates,
    total,
    page,
    totalPages,
    search,
    isLoading,
    error,
    setSearch,
    setPage,
    refresh: () =>
      loadCandidates({
        page,
        page_size: 10,
        ...(search ? { search } : {}),
      }),
  };
}