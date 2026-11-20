import { useCallback, useEffect, useState } from 'react';

import { getJobs } from '../services/jobService';

import type {
  Job,
  JobFilters,
  JobListResponse,
} from '../types/job';

interface UseJobsResult {
  jobs: Job[];
  pagination: Omit<JobListResponse, 'items'> | null;
  isLoading: boolean;
  error: string | null;
  filters: JobFilters;
  setFilters: (filters: JobFilters) => void;
  refresh: () => Promise<void>;
}

export function useJobs(): UseJobsResult {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [pagination, setPagination] =
    useState<Omit<JobListResponse, 'items'> | null>(null);

  const [filters, setFiltersState] = useState<JobFilters>({
    page: 1,
    page_size: 10,
  });

  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const setFilters = useCallback((nextFilters: JobFilters) => {
    setFiltersState((current) => ({
      ...current,
      ...nextFilters,
    }));
  }, []);

  const refresh = useCallback(async () => {
    setIsLoading(true);
    setError(null);

    try {
      const response = await getJobs(filters);

      setJobs(response.items);
      setPagination({
        total: response.total,
        page: response.page,
        page_size: response.page_size,
        total_pages: response.total_pages,
      });
    } catch {
      setError('Unable to load jobs. Please try again.');
    } finally {
      setIsLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    let active = true;

    getJobs(filters)
      .then((response) => {
        if (!active) return;

        setJobs(response.items);
        setPagination({
          total: response.total,
          page: response.page,
          page_size: response.page_size,
          total_pages: response.total_pages,
        });
        setError(null);
      })
      .catch(() => {
        if (active) {
          setError('Unable to load jobs. Please try again.');
        }
      })
      .finally(() => {
        if (active) {
          setIsLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, [filters]);

  return {
    jobs,
    pagination,
    isLoading,
    error,
    filters,
    setFilters,
    refresh,
  };
}