import { createBrowserRouter, RouterProvider, Navigate } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import PrivateRoute from './components/PrivateRoute';
import HomePage from './pages/HomePage';
import LoginPage from './pages/LoginPage';
import SignupPage from './pages/SignupPage';
import VerifyEmailPage from './pages/VerifyEmailPage';
import ProfilePage from './pages/ProfilePage';
import SchedulePage from './pages/SchedulePage';
import AdminSchedulePage from './pages/AdminSchedulePage';
import AdminInstructorsPage from './pages/AdminInstructorsPage';
import AdminStudentsPage from './pages/AdminStudentsPage';
import AdminGroupsPage from './pages/AdminGroupsPage';
import AdminCabinetsPage from './pages/AdminCabinetsPage';
import AdminVehiclesPage from './pages/AdminVehiclesPage';
import AdminCategoriesPage from './pages/AdminCategoriesPage';
import AdminTransmissionsPage from './pages/AdminTransmissionsPage';
import AdminCategoryTransmissionsPage from './pages/AdminCategoryTransmissionsPage';
import TestingPage from './pages/TestingPage';
import TestUploadPage from './pages/TestUploadPage';
import StudentRequestsPage from './pages/StudentRequestsPage';
import AdminRequestsPage from './pages/AdminRequestsPage';

const router = createBrowserRouter([
  { path: '/', element: <HomePage /> },
  { path: '/login', element: <LoginPage /> },
  { path: '/signup', element: <SignupPage /> },
  { path: '/verify-email', element: <VerifyEmailPage /> },
  {
    path: '/profile',
    element: (
      <PrivateRoute>
        <ProfilePage />
      </PrivateRoute>
    ),
  },
  {
    path: '/schedule/:entityType/:entityId',
    element: (
      <PrivateRoute>
        <SchedulePage />
      </PrivateRoute>
    ),
  },
  {
    path: '/admin/schedule',
    element: (
      <PrivateRoute allowedRoles={['admin']}>
        <AdminSchedulePage />
      </PrivateRoute>
    ),
  },
  {
    path: '/admin/instructors',
    element: (
      <PrivateRoute allowedRoles={['admin']}>
        <AdminInstructorsPage />
      </PrivateRoute>
    ),
  },
  {
    path: '/admin/students',
    element: (
      <PrivateRoute allowedRoles={['admin']}>
        <AdminStudentsPage />
      </PrivateRoute>
    ),
  },
  {
    path: '/admin/groups',
    element: (
      <PrivateRoute allowedRoles={['admin']}>
        <AdminGroupsPage />
      </PrivateRoute>
    ),
  },
  {
    path: '/admin/cabinets',
    element: (
      <PrivateRoute allowedRoles={['admin']}>
        <AdminCabinetsPage />
      </PrivateRoute>
    ),
  },
  {
    path: '/admin/vehicles',
    element: (
      <PrivateRoute allowedRoles={['admin']}>
        <AdminVehiclesPage />
      </PrivateRoute>
    ),
  },
  {
    path: '/admin/categories',
    element: (
      <PrivateRoute allowedRoles={['admin']}>
        <AdminCategoriesPage />
      </PrivateRoute>
    ),
  },
  {
    path: '/admin/transmissions',
    element: (
      <PrivateRoute allowedRoles={['admin']}>
        <AdminTransmissionsPage />
      </PrivateRoute>
    ),
  },
  {
    path: '/admin/category-transmissions',
    element: (
      <PrivateRoute allowedRoles={['admin']}>
        <AdminCategoryTransmissionsPage />
      </PrivateRoute>
    ),
  },
  {
    path: '/requests',
    element: (
      <PrivateRoute allowedRoles={['student']}>
        <StudentRequestsPage />
      </PrivateRoute>
    ),
  },
  {
    path: '/admin/requests',
    element: (
      <PrivateRoute allowedRoles={['admin']}>
        <AdminRequestsPage />
      </PrivateRoute>
    ),
  },
  {
    path: '/testing',
    element: (
      <PrivateRoute>
        <TestingPage />
      </PrivateRoute>
    ),
  },
  {
    path: '/admin/testing/upload',
    element: (
      <PrivateRoute allowedRoles={['admin']}>
        <TestUploadPage />
      </PrivateRoute>
    ),
  },
  { path: '*', element: <Navigate to="/" replace /> },
]);

export default function App() {
  return (
    <AuthProvider>
      <RouterProvider router={router} />
    </AuthProvider>
  );
}
