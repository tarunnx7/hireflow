import { useEffect, useState } from 'react';

import { getInterviews } from '../services/interviewService';

import type {
  Interview,
  InterviewFilters,
  InterviewStatus,
} from '../types/interview';

export function useInterviews() {
  const [interviews, setInterviews] = useState<Interview[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [status, setStatus] = useState<InterviewStatus | ''>('');
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    const filters: InterviewFilters = {
      page,
      page_size: 10,
      ...(status ? { status } : {}),
    };

    getInterviews(filters)
      .then((response) => {
        if (!active) return;

        setInterviews(response.items);
        setTotal(response.total);
        setTotalPages(response.total_pages);
        setError(null);
      })
      .catch(() => {
        if (active) setError('Unable to load interviews.');
      })
      .finally(() => {
        if (active) setIsLoading(false);
      });

    return () => {
      active = false;
    };
  }, [page, status]);

  return {
    interviews,
    total,
    page,
    totalPages,
    status,
    isLoading,
    error,
    setPage,
    setStatus,
  };
}