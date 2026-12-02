import {
  BrowserRouter,
  Navigate,
  Route,
  Routes,
} from 'react-router-dom';

import AppLayout from '../../components/layout/AppLayout';

// Authentication
import LoginPage from '../../features/auth/pages/loginPage';
import SignupPage from '../../features/auth/pages/SignupPage';
import AcceptInvitationPage from '../../features/team/pages/AcceptInvitationPage';

// Dashboard
import DashboardPage from '../../features/dashboard/pages/DashboardPage';

// Jobs
import JobsPage from '../../features/jobs/pages/jobPage';
import CreateJobPage from '../../features/jobs/pages/CreateJobPage';
import InternalJobDetailsPage from '../../features/jobs/pages/JobDetailsPage';

// Candidates
import CandidatesPage from '../../features/candidates/pages/candidatesPage';
import CreateCandidatePage from '../../features/candidates/pages/CreateCandidatePage';
import CandidateDetailsPage from '../../features/candidates/pages/CandidateDetailsPage';

// Applications
import ApplicationsPage from '../../features/applications/pages/ApplicationsPage';

// Interviews
import InterviewsPage from '../../features/interviews/pages/InterviewsPage';
import ScheduleInterviewPage from '../../features/interviews/pages/ScheduleInterviewPage';
import InterviewDetailsPage from '../../features/interviews/pages/InterviewDetailsPage';

// Notifications
import NotificationsPage from '../../features/notifications/pages/NotificationsPage';

// Team
import TeamPage from '../../features/team/pages/TeamPage';

// Settings
import SettingsPage from '../../features/settings/pages/SettingsPage';

// Careers
import CareersPage from '../../features/careers/pages/CareersPage';
import JobDetailsPage from '../../features/careers/pages/JobDetailsPage';
import ApplyPage from '../../features/careers/pages/ApplyPage';

// Marketing
import LandingPage from '../../features/marketing/pages/LandingPage';

// Shared
import NotFoundPage from '../pages/NotfoundPage';
import ProtectedRoute from './ProtectedRoute';

export default function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Public marketing website */}
        <Route path="/" element={<LandingPage />} />

        {/* Public careers portal */}
        <Route path="/careers" element={<CareersPage />} />

        <Route
          path="/careers/:organizationSlug"
          element={<CareersPage />}
        />

        <Route
          path="/careers/:organizationSlug/jobs/:jobId"
          element={<JobDetailsPage />}
        />

        <Route
          path="/careers/:organizationSlug/apply/:jobId"
          element={<ApplyPage />}
        />

        {/* Authentication */}
        <Route path="/login" element={<LoginPage />} />
        <Route path="/signup" element={<SignupPage />} />
        <Route
          path="/accept-invitation"
          element={<AcceptInvitationPage />}
        />

        {/* Protected workspace */}
        <Route element={<ProtectedRoute />}>
          <Route element={<AppLayout />}>
            {/* Overview */}
            <Route path="/app" element={<DashboardPage />} />

            {/* Jobs */}
            <Route path="/app/jobs" element={<JobsPage />} />

            <Route
              path="/app/jobs/new"
              element={<CreateJobPage />}
            />

            <Route
              path="/app/jobs/:jobId"
              element={<InternalJobDetailsPage />}
            />

            {/* Candidates */}
            <Route
              path="/app/candidates"
              element={<CandidatesPage />}
            />

            <Route
              path="/app/candidates/new"
              element={<CreateCandidatePage />}
            />

            <Route
              path="/app/candidates/:candidateId"
              element={<CandidateDetailsPage />}
            />

            {/* Applications */}
            <Route
              path="/app/applications"
              element={<ApplicationsPage />}
            />

            {/* Interviews */}
            <Route
              path="/app/interviews"
              element={<InterviewsPage />}
            />

            <Route
              path="/app/interviews/new"
              element={<ScheduleInterviewPage />}
            />

            <Route
              path="/app/interviews/:interviewId"
              element={<InterviewDetailsPage />}
            />

            {/* Notifications */}
            <Route
              path="/app/notifications"
              element={<NotificationsPage />}
            />

            {/* Organization */}
            <Route
              path="/app/team"
              element={<TeamPage />}
            />

            {/* Settings */}
            <Route
              path="/app/settings"
              element={<SettingsPage />}
            />
          </Route>

          {/* Legacy redirects */}
          <Route
            path="/jobs"
            element={<Navigate to="/app/jobs" replace />}
          />

          <Route
            path="/jobs/new"
            element={<Navigate to="/app/jobs/new" replace />}
          />
        </Route>

        {/* Not found */}
        <Route
          path="/404"
          element={<NotFoundPage />}
        />

        <Route
          path="*"
          element={<Navigate to="/404" replace />}
        />
      </Routes>
    </BrowserRouter>
  );
}